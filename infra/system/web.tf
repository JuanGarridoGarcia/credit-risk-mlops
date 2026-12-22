# How the services are reached (D-188): HTTPS at four addresses of CloudFront, which goes
# into the VPC through a VPC origin to one internal load balancer; the load balancer sends
# each request to its service by the header X-Service that each distribution adds.
# All four ask for a password: MLflow, Prefect and Grafana share one, the API, with the live
# demo site, has another (D-261), and its own keys behind it (D-118).

# Internal: no address on the internet. No access log: it needs a bucket and a session
# lasts hours.
resource "aws_lb" "main" {
  name                       = local.project
  internal                   = true
  load_balancer_type         = "application"
  subnets                    = aws_subnet.app[*].id
  security_groups            = [aws_security_group.alb.id]
  drop_invalid_header_fields = true
  enable_deletion_protection = false

  # Watched by the kill switch for all its life (killswitch.tf).
  depends_on = [aws_scheduler_schedule.killswitch]
}

resource "aws_lb_target_group" "web" {
  for_each = local.web

  name                 = "${local.project}-${each.key}"
  port                 = each.value.port
  protocol             = "HTTP"
  target_type          = "ip"
  vpc_id               = aws_vpc.main.id
  deregistration_delay = 5

  health_check {
    path                = each.value.health
    matcher             = "200"
    interval            = 15
    healthy_threshold   = 2
    unhealthy_threshold = 5
  }
}

# HTTP between CloudFront and the load balancer, inside the network of AWS: HTTPS here
# would need a certificate for a domain of our own, which comes with F8 (D-188). The
# viewer always speaks HTTPS to CloudFront.
#trivy:ignore:AVD-AWS-0054
resource "aws_lb_listener" "http" {
  load_balancer_arn = aws_lb.main.arn
  port              = 80
  protocol          = "HTTP"

  default_action {
    type = "fixed-response"

    fixed_response {
      content_type = "text/plain"
      message_body = "Not found"
      status_code  = "404"
    }
  }
}

resource "aws_lb_listener_rule" "web" {
  for_each = local.web

  listener_arn = aws_lb_listener.http.arn
  priority     = 10 + index(keys(local.web), each.key)

  action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.web[each.key].arn
  }

  condition {
    http_header {
      http_header_name = "X-Service"
      values           = [each.key]
    }
  }
}

resource "aws_cloudfront_vpc_origin" "alb" {
  vpc_origin_endpoint_config {
    name                   = local.project
    arn                    = aws_lb.main.arn
    http_port              = 80
    https_port             = 443
    origin_protocol_policy = "http-only"

    origin_ssl_protocols {
      items    = ["TLSv1.2"]
      quantity = 1
    }
  }
}

resource "aws_cloudfront_function" "password" {
  for_each = { "web-password" = var.web_user, "demo-password" = var.demo_user }

  name    = "${local.project}-${each.key}"
  runtime = "cloudfront-js-2.0"
  comment = each.key == "web-password" ? "The password in front of MLflow, Prefect and Grafana (D-188)" : "The password in front of the live demo site and the API (D-261)"
  publish = true
  code = templatefile("${path.module}/functions/basic_auth.js.tftpl", {
    expected_sha256 = sha256("Basic ${base64encode("${each.value}:${random_password.session[each.key].result}")}")
  })
}

# Managed policies of CloudFront: nothing is cached (every answer is live), and the request
# reaches the service as the viewer sent it.
locals {
  caching_disabled   = "4135ea2d-6df8-44a3-9df3-4b5a84be39ad"
  all_viewer_headers = "216adef6-5c7f-47e4-b989-5492eafa07d3"
}

# The default certificate of CloudFront (*.cloudfront.net): a domain of our own comes with
# F8. No access log and no WAF: both cost, and every service behind is closed by a
# password.
#trivy:ignore:AVD-AWS-0010
#trivy:ignore:AVD-AWS-0011
resource "aws_cloudfront_distribution" "web" {
  for_each = local.web

  enabled         = true
  comment         = "${local.project} ${each.key}"
  price_class     = "PriceClass_100"
  http_version    = "http2and3"
  is_ipv6_enabled = true

  origin {
    origin_id   = "alb"
    domain_name = aws_lb.main.dns_name

    vpc_origin_config {
      vpc_origin_id = aws_cloudfront_vpc_origin.alb.id
    }

    custom_header {
      name  = "X-Service"
      value = each.key
    }
  }

  default_cache_behavior {
    target_origin_id         = "alb"
    viewer_protocol_policy   = "redirect-to-https"
    allowed_methods          = ["GET", "HEAD", "OPTIONS", "PUT", "POST", "PATCH", "DELETE"]
    cached_methods           = ["GET", "HEAD"]
    cache_policy_id          = local.caching_disabled
    origin_request_policy_id = local.all_viewer_headers

    function_association {
      event_type   = "viewer-request"
      function_arn = aws_cloudfront_function.password[each.value.asks_for].arn
    }
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    cloudfront_default_certificate = true
  }
}
