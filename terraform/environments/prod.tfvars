environment        = "prod"
namespace          = "vector-platform-prod"
backend            = "pgvector"
store_storage_size = "200Gi"

# Use a managed, multi-AZ pgvector RDS instance in production.
enable_managed_pgvector = true
aws_region              = "us-east-1"
rds_instance_class      = "db.r6g.large"
rds_allocated_storage   = 200
rds_username            = "vectors"
# rds_password supplied via TF_VAR_rds_password
rds_subnet_ids             = ["subnet-aaaa1111", "subnet-bbbb2222"]
rds_vpc_security_group_ids = ["sg-0123456789abcdef0"]
