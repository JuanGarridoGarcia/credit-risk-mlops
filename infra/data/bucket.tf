# The data bucket (D-189): private, encrypted, HTTPS only.
# No access log: it needs a second bucket, and only the roles of the project reach this one.
# No versioning: every file in it can be made again (the source comes from Kaggle and its
# hash is checked, the rest is derived), and old versions would only cost.
#trivy:ignore:AVD-AWS-0089
#trivy:ignore:AVD-AWS-0090
resource "aws_s3_bucket" "data" {
  bucket        = "${local.project}-data-${data.aws_caller_identity.current.account_id}"
  force_destroy = false

  # Turning the system off never touches this bucket: it is not in that stack, and here
  # Terraform refuses to destroy it (T42.7).
  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_s3_bucket_ownership_controls" "data" {
  bucket = aws_s3_bucket.data.id

  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}

resource "aws_s3_bucket_public_access_block" "data" {
  bucket = aws_s3_bucket.data.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Encrypted with the key S3 manages, as the state bucket (D-184).
#trivy:ignore:AVD-AWS-0132
resource "aws_s3_bucket_server_side_encryption_configuration" "data" {
  bucket = aws_s3_bucket.data.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# The files of each session expire by themselves (T42.9): nothing of a session is left
# that costs, even if the session ended badly. Nothing else expires: the photos under
# golden/, the source and its prepared copy stay (T46.17).
resource "aws_s3_bucket_lifecycle_configuration" "data" {
  bucket = aws_s3_bucket.data.id

  rule {
    id     = "sessions-expire"
    status = "Enabled"

    filter {
      prefix = "sessions/"
    }

    expiration {
      days = local.session_days
    }
  }

  # The checkpoints of a build expire by themselves too (D-217): a build that failed and
  # was never resumed leaves nothing that costs month after month. A build resumes from
  # them within these days, or starts again from T0 (D-220).
  rule {
    id     = "checkpoints-expire"
    status = "Enabled"

    filter {
      prefix = "checkpoints/"
    }

    expiration {
      days = local.checkpoint_days
    }
  }

  rule {
    id     = "unfinished-uploads"
    status = "Enabled"

    filter {}

    abort_incomplete_multipart_upload {
      days_after_initiation = 1
    }
  }
}

resource "aws_s3_bucket_policy" "data" {
  bucket = aws_s3_bucket.data.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "HttpsOnly"
        Effect    = "Deny"
        Principal = "*"
        Action    = "s3:*"
        Resource  = [aws_s3_bucket.data.arn, "${aws_s3_bucket.data.arn}/*"]
        Condition = { Bool = { "aws:SecureTransport" = "false" } }
      },
    ]
  })

  depends_on = [aws_s3_bucket_public_access_block.data]
}
