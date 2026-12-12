# Terraform for Enterprise AI Knowledge Assistant.

This Terraform defines Azure + Cloudflare reference infrastructure (resource
group, ACR, Log Analytics, AKS, PostgreSQL Flexible Server, Key Vault,
Cloudflare ruleset). All cloud resources are opt-in via
`enable_cloud_resources = true` and are NOT provisioned by default. The module
passes `terraform fmt`, `terraform init -backend=false`, and `terraform validate`
with pinned providers (azurerm 4.55.0, cloudflare 5.1.0, random 3.6.3).

Remote state: see backend/backend-remote.tfbackend.example (opt-in).

No Azure subscription, identity, or remote-state backend is configured in this
repository. `terraform plan`/`apply` require an approved subscription, identity,
and bootstrapped remote state.
