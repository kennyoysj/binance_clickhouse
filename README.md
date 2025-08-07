## Install 

```
poetry install
clickhouse-client -h xxx < {REPO_PATH}/quantguard/quantguard/dao/v1.sql

vim {REPO_PATH}/account.toml
# 指定 api_key secret password

cp {REPO_PATH}/quantguard/config/settings.yml {REPO_PATH}/quantguard/config/settings.local.yml
# 指定 SYNC_OMEGA.config_file: "{REPO_PATH}/account.toml"
# 指定 CLICKHOUSE
```


## Usage
```
# account:  {REPO_PATH}/account.toml 里面配置的 account 列表

poetry run quantguard sync --account name --days 10

# share portfolio: https://github.com/cybernonce/quantguard/blob/main/quantguard/worker/share.py#L52
# turnover portfolio: https://github.com/cybernonce/quantguard/blob/main/quantguard/worker/turnover.py#L46
poetry run quantguard share --portfolio name
poetry run quantguard turnover --portfolio name
```

## 币安数据对接说明
- [X] [websocket 订阅数据实时推送字段说明](https://github.com/cybernonce/quantguard/blob/ouyang_binance/quantguard/exchange/BN/doc/%E6%95%B0%E6%8D%AEws%E8%AE%A2%E9%98%85%E6%95%B0%E6%8D%AE%E5%AF%B9%E6%8E%A5%E6%96%87%E6%A1%A3.md)

- [X] [HTTP Api数据获取字段说明](https://github.com/cybernonce/quantguard/blob/ouyang_binance/quantguard/exchange/BN/doc/HttpAPI%E6%95%B0%E6%8D%AE%E5%BA%93%E5%AF%B9%E6%8E%A5%E6%96%87%E6%A1%A3V2.md)

- [X] [关键字段映射说明](https://github.com/cybernonce/quantguard/blob/ouyang_binance/quantguard/exchange/BN/doc/%E5%85%B3%E9%94%AE%E5%AD%97%E6%AE%B5%E6%98%A0%E5%B0%84%E8%A1%A8.md)

- [X] [基础表字段整理](https://github.com/cybernonce/quantguard/blob/ouyang_binance/quantguard/exchange/BN/doc/%E5%9F%BA%E7%A1%80%E8%A1%A8%E5%AD%97%E6%AE%B5%E8%AE%BE%E8%AE%A1%E6%95%B4%E7%90%86.md)