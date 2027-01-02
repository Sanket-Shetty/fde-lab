# Talk to Floci, not to the real AWS. In every new terminal tab: source cloud/env.sh
eval "$(floci env)"
export AWS_DEFAULT_REGION=ap-south-1 # Mumbai
export AWS_PAGER=""                  # print answers here, don't open a viewer
# Terraform: the database password comes from .env, and the big AWS plugin is downloaded only once
export TF_VAR_db_admin_password=$(grep ^RDS_ADMIN_PASSWORD= .env | cut -d= -f2)
export TF_PLUGIN_CACHE_DIR=$HOME/.terraform.d/plugin-cache
mkdir -p "$TF_PLUGIN_CACHE_DIR"
