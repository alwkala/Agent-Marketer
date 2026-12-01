# Meta Ads Integration

<span class="status-badge status-external">EXTERNAL INTEGRATION</span>

Meta Ads (`Facebook & Instagram`) is operated through `pipeboard-ads` (`meta_ads_*` read + write with `PAUSED` defaults) and `adspirer-analytics` (`meta_ads_analytics` read-only). Always inspect account currency/timezone (`meta_ads_get_account_info`) and separate messaging conversions from pixel purchases.
