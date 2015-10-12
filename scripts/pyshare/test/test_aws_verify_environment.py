from pyshare import aws_verify_environment


def test_validate_s3():
    aws_verify_environment.validate_image_bucket('pytest')


