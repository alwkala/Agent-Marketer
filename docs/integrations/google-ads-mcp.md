# Google Ads MCP (`googleads/google-ads-mcp` `v0.0.6`)

<span class="status-badge status-external">EXTERNAL INTEGRATION</span>

- **Tools:** `customers_list_accessible_customers`, `search_search`, `metadata_get_resource_metadata`, `assets_create_asset`, `assets_upload_video_asset`, `labels_manage_labels`, `labels_manage_label_associations`.
- **Config:** `tools/google_ads/tools_config.yaml` and `tools/google_ads/gaql_library.yaml` (`8` presets).
- **Auth & Limitations:** Uses GCP Application Default Credentials (`gcloud auth application-default login`); Explorer Access to live production accounts requires active GCP Cloud Billing. Never run `google-ads-mcp --help` (blocks on `stdio`).
