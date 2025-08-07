
DROP DICTIONARY IF EXISTS strategy_hub.account_dictionary;

CREATE DICTIONARY strategy_hub.account_dictionary
(
    `id` Int32,
    `exchange` String,
    `name` String,
    `api_key` String,
    `secret_key` String,
    `passphase` String,
    `status` String,
    `group` String,
    `created_at` DateTime,
    `updated_at` DateTime,
    `ip` String,
    `type` String,
    `account` String,
    `mark_name` String
)
PRIMARY KEY id
SOURCE(MYSQL(
    HOST '127.0.0.1'
    PORT 3306
    USER 'trader-system'
    PASSWORD '45829op879^*()'
    DB 'strategy_hub'
    TABLE 'account'
))
LIFETIME(MIN 30 MAX 60)
LAYOUT(COMPLEX_KEY_HASHED());


drop table if exists strategy_hub.account;

CREATE TABLE IF NOT EXISTS strategy_hub.account
(
    `id` Int32,
    `exchange` String,
    `name` String,
    `api_key` String,
    `secret_key` String,
    `passphase` String,
    `status` String,
    `group` String,
    `created_at` DateTime,
    `updated_at` DateTime,
    `ip` String,
    `type` String,
    `account` String,
    `mark_name` String
)
ENGINE = Dictionary(strategy_hub.account_dictionary)