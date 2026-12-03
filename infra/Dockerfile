# Terraform in a container, so it doesn't need to be installed locally.
FROM hashicorp/terraform:1.14

# Writable HOME when running as a non-root user (see compose.yaml).
ENV HOME=/tmp
WORKDIR /infra
# The base image's ENTRYPOINT is already `terraform`.
CMD ["-help"]
