package aws.s3_public

default deny = []

deny[issue] {
  some i
  res := input.resources[i]
  res.resource_type == "aws_s3_bucket"
  acl := res.attributes.acl
  acl == "public-read" or acl == "public-read-write"

  issue := {
    "id": "AWS_S3_PUBLIC_ACL",
    "severity": "high",
    "resource": sprintf("%s.%s", [res.resource_type, res.name]),
    "description": "S3 bucket has a public ACL.",
    "recommendation": "Use private ACL and bucket policies to control access.",
  }
}

