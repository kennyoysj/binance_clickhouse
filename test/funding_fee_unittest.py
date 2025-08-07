import json
import unittest
from datetime import datetime
from quantguard.exchange.binance.parser.fundingFee import FundingFee
from quantguard.dao.funding_fee import FundingFee as BaseFundingFee
from quantguard.common.enums import MarketType, ExchangeName, MessageTopic


class TestFundingFeeParser(unittest.TestCase):

    def setUp(self):
        # 测试数据初始化
        self.pm_ufutures_http_funding_fee = {
            'asset': 'USDT',
            'income': '-0.08473448',
            'incomeType': 'FUNDING_FEE',
            'info': 'FUNDING_FEE',
            'period': 28800,
            'symbol': 'ETHUSDT',
            'time': '1753344000000',
            'tradeId': '',
            'tranId': '6736966840406970'
        }

        self.ufutures_http_funding_fee = {
            'asset': 'USDT',
            'income': '-0.03459430',
            'incomeType': 'FUNDING_FEE',
            'info': 'FUNDING_FEE',
            'period': 28800,
            'symbol': 'BTCUSDT',
            'time': '1753430400000',
            'tradeId': '',
            'tranId': '10360812361403530'
        }

        # 元数据配置
        self.pm_meta = {
            "acc": "test_pm_account",
            "exchange": ExchangeName.BINANCE.value,
            "is_portfolio_margin": True
        }

        self.classic_meta = {
            "acc": "test_classic_account",
            "exchange": ExchangeName.BINANCE.value,
            "is_portfolio_margin": False
        }

    def _build_test_funding_fee(self, funding_data, market_type, is_pm=False):
        """构建测试资金费率对象"""
        meta = self.pm_meta.copy() if is_pm else self.classic_meta.copy()
        meta["market_type"] = market_type

        return FundingFee.build_message(
            clazz=FundingFee,
            info=[funding_data],
            topic=MessageTopic.BINANCE_LEDGER_TOPIC,
            account_name=meta["acc"],
            is_profile_margin=is_pm,
            type=market_type
        )

    def _assert_common_fields(self, parsed, source, is_pm=False):
        """验证资金费率通用字段"""
        # 基础信息字段
        expected_name = self.pm_meta["acc"] if is_pm else self.classic_meta["acc"]
        self.assertEqual(parsed.name, expected_name)
        self.assertEqual(parsed.exchange, ExchangeName.BINANCE.value)

        # 资产信息字段
        symbol = source["symbol"]
        quote_asset = source["asset"]
        base_asset = symbol.replace(quote_asset, '')
        self.assertEqual(parsed.base_asset, base_asset)
        self.assertEqual(parsed.quote_asset, quote_asset)

        # 资金费率特定字段
        self.assertEqual(float(parsed.value), float(source["income"]))
        self.assertEqual(parsed.period, int(source["period"]))
        self.assertEqual(parsed.ddl, int(source["time"]))
        self.assertEqual(parsed.c_time, int(source["time"]))

    def test_pm_ufutures_http_funding_fee_full_fields(self):
        """PM账号UFUTURES市场HTTP资金费率全字段验证"""
        funding_fee = self._build_test_funding_fee(
            self.pm_ufutures_http_funding_fee,
            MarketType.UFUTURES.value,
            is_pm=True
        )
        result = funding_fee.parse()
        self.assertEqual(len(result), 1)
        parsed = result[0]
        source = self.pm_ufutures_http_funding_fee

        # 通用字段验证
        self._assert_common_fields(parsed, source, is_pm=True)

        # 特定验证
        self.assertEqual(parsed.base_asset, "ETH")
        self.assertEqual(parsed.quote_asset, "USDT")
        self.assertEqual(float(parsed.value), -0.08473448)
        self.assertEqual(parsed.period, 28800)

    def test_classic_ufutures_http_funding_fee_full_fields(self):
        """经典账号UFUTURES市场HTTP资金费率全字段验证"""
        funding_fee = self._build_test_funding_fee(
            self.ufutures_http_funding_fee,
            MarketType.UFUTURES.value
        )
        result = funding_fee.parse()
        self.assertEqual(len(result), 1)
        parsed = result[0]
        source = self.ufutures_http_funding_fee

        # 通用字段验证
        self._assert_common_fields(parsed, source)

        # 特定验证
        self.assertEqual(parsed.base_asset, "BTC")
        self.assertEqual(parsed.quote_asset, "USDT")
        self.assertEqual(float(parsed.value), -0.03459430)
        self.assertEqual(parsed.ddl, 1753430400000)

    def test_pm_ufutures_http_funding_fee(self):
        """测试PM账号UFUTURES市场HTTP资金费率解析"""
        funding_fee = self._build_test_funding_fee(
            self.pm_ufutures_http_funding_fee,
            MarketType.UFUTURES.value,
            is_pm=True
        )
        result = funding_fee.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.pm_ufutures_http_funding_fee, is_pm=True)
        self.assertEqual(parsed.base_asset, "ETH")

    def test_classic_ufutures_http_funding_fee(self):
        """测试经典账号UFUTURES市场HTTP资金费率解析"""
        funding_fee = self._build_test_funding_fee(
            self.ufutures_http_funding_fee,
            MarketType.UFUTURES.value
        )
        result = funding_fee.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.ufutures_http_funding_fee)
        self.assertEqual(parsed.base_asset, "BTC")

    def test_unsupported_market_type(self):
        """测试不支持的市场类型"""
        funding_fee = self._build_test_funding_fee(
            self.ufutures_http_funding_fee,
            MarketType.SPOT.value  # SPOT市场不支持资金费率
        )
        result = funding_fee.parse()
        self.assertEqual(len(result), 0)

    def test_negative_funding_fee(self):
        """测试负值资金费率"""
        funding_fee = self._build_test_funding_fee(
            self.pm_ufutures_http_funding_fee,
            MarketType.UFUTURES.value,
            is_pm=True
        )
        result = funding_fee.parse()
        parsed = result[0]
        self.assertLess(float(parsed.value), 0)

    def test_positive_funding_fee(self):
        """测试正值资金费率"""
        test_data = {
            'asset': 'USDT',
            'income': '0.05678912',  # 正值
            'incomeType': 'FUNDING_FEE',
            'info': 'FUNDING_FEE',
            'period': 28800,
            'symbol': 'ETHUSDT',
            'time': '1753344000000',
            'tradeId': '',
            'tranId': '6736966840406970'
        }

        funding_fee = self._build_test_funding_fee(
            test_data,
            MarketType.UFUTURES.value,
            is_pm=True
        )
        result = funding_fee.parse()
        parsed = result[0]
        self.assertGreater(float(parsed.value), 0)

    def test_multiple_funding_fees(self):
        """测试多个资金费率记录"""
        test_data = [
            self.pm_ufutures_http_funding_fee,
            {
                'asset': 'USDT',
                'income': '0.02568934',
                'incomeType': 'FUNDING_FEE',
                'info': 'FUNDING_FEE',
                'period': 28800,
                'symbol': 'BTCUSDT',
                'time': '1753430400000',
                'tradeId': '',
                'tranId': '10360812361403530'
            }
        ]

        funding_fee = FundingFee.build_message(
            clazz=FundingFee,
            info=test_data,
            topic=MessageTopic.BINANCE_LEDGER_TOPIC,
            account_name=self.pm_meta["acc"],
            is_profile_margin=True,
            type=MarketType.UFUTURES.value
        )

        result = funding_fee.parse()
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].base_asset, "ETH")
        self.assertEqual(result[1].base_asset, "BTC")


if __name__ == '__main__':
    unittest.main()