branch_protection:
  require_signed_commits: false
  require_linear_history: false
  allow_force_pushes: false
  allow_deletions: false
  required_approving_review_count: 1
  required_status_checks:
    - "AI Knowledge Assistant CI"
  includes:
    - main
    - development
