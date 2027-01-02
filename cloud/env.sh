# Talk to Floci, not to the real AWS. In every new terminal tab: source cloud/env.sh
eval "$(floci env)"
export AWS_DEFAULT_REGION=ap-south-1 # Mumbai
export AWS_PAGER=""                  # print answers here, don't open a viewer
