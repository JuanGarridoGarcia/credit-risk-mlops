# T42.6, T42.7 and T42.9 (their part in the data stack): the bucket that outlives every
# session (D-189), checked without AWS, approved by Juan on 2026-12-01. The provider is
# simulated: nothing is created and no credential is needed.

mock_provider "aws" {
  mock_data "aws_caller_identity" {
    defaults = { account_id = "123456789012" }
  }
  mock_resource "aws_s3_bucket" {
    defaults = { arn = "arn:aws:s3:::credit-risk-data-123456789012" }
  }
}

# T42.6
run "the_data_bucket_is_private_encrypted_and_https_only" {
  assert {
    condition     = aws_s3_bucket.data.bucket == "credit-risk-data-123456789012"
    error_message = "The data bucket is named after the account, as infra/system looks for it."
  }
  assert {
    condition = alltrue([
      aws_s3_bucket_public_access_block.data.block_public_acls,
      aws_s3_bucket_public_access_block.data.block_public_policy,
      aws_s3_bucket_public_access_block.data.ignore_public_acls,
      aws_s3_bucket_public_access_block.data.restrict_public_buckets,
    ])
    error_message = "The data bucket can never be public."
  }
  assert {
    condition     = one(aws_s3_bucket_ownership_controls.data.rule).object_ownership == "BucketOwnerEnforced"
    error_message = "No object can carry an ACL of its own."
  }
  assert {
    condition = [
      for rule in aws_s3_bucket_server_side_encryption_configuration.data.rule :
      rule.apply_server_side_encryption_by_default[0].sse_algorithm
    ] == ["AES256"]
    error_message = "The data bucket is encrypted."
  }
  assert {
    condition = anytrue([
      for statement in jsondecode(aws_s3_bucket_policy.data.policy).Statement :
      try(
        statement.Effect == "Deny" && statement.Action == "s3:*"
        && statement.Condition.Bool["aws:SecureTransport"] == "false",
        false,
      )
    ])
    error_message = "The data bucket refuses every request that is not HTTPS."
  }
}

# T42.7 (with tests/unit/test_infra.py, which checks that the system never manages a
# bucket and that this one cannot be destroyed)
run "the_data_bucket_is_never_emptied_by_terraform" {
  assert {
    condition     = aws_s3_bucket.data.force_destroy == false
    error_message = "Terraform never empties the data bucket to delete it."
  }
}

# T42.9
run "the_files_of_a_session_expire_by_themselves" {
  assert {
    condition = anytrue([
      for rule in aws_s3_bucket_lifecycle_configuration.data.rule :
      rule.status == "Enabled" && one(rule.filter).prefix == "sessions/" && one(rule.expiration).days == 2
    ])
    error_message = "Everything under sessions/ is deleted two days after it was written."
  }
  assert {
    condition = alltrue([
      for rule in aws_s3_bucket_lifecycle_configuration.data.rule :
      contains(["sessions-expire", "checkpoints-expire"], rule.id) || try(one(rule.expiration).days, null) == null
    ])
    error_message = "Nothing outside sessions/ and checkpoints/ (T46.17) expires: the source and its prepared copy stay."
  }
  assert {
    condition = anytrue([
      for rule in aws_s3_bucket_lifecycle_configuration.data.rule :
      rule.status == "Enabled" && try(one(rule.abort_incomplete_multipart_upload).days_after_initiation, 0) == 1
    ])
    error_message = "An upload left half done is removed after a day."
  }
}

# T46.17
run "the_checkpoints_of_a_build_expire_by_themselves_and_nothing_else_does" {
  assert {
    condition = anytrue([
      for rule in aws_s3_bucket_lifecycle_configuration.data.rule :
      rule.status == "Enabled" && one(rule.filter).prefix == "checkpoints/" && one(rule.expiration).days == 7
    ])
    error_message = "Everything under checkpoints/ is deleted seven days after it was written (D-217)."
  }
  assert {
    condition = alltrue([
      for rule in aws_s3_bucket_lifecycle_configuration.data.rule :
      try(one(rule.expiration).days, null) == null || contains(["sessions/", "checkpoints/"], one(rule.filter).prefix)
    ])
    error_message = "Only sessions/ and checkpoints/ expire: the photos under golden/, raw/ and simulator/ never do."
  }
  assert {
    condition     = output.checkpoint_days == 7 && output.session_days == 2
    error_message = "Checkpoints last 7 days and sessions 2."
  }
  # That the bucket keeps no old versions is checked in tests/unit/test_infra.py.
}
