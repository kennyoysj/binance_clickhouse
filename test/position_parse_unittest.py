import json
import unittest
from quantguard.exchange.binance.parser.position import Position
from quantguard.common.enums import MarketType, ExchangeName, MessageTopic


class TestPositionParser(unittest.TestCase):

    def setUp(self):
        # 测试数据初始化
        self.pm_ufutures_http_position = {
            "symbol": "ETHUSDT",
            "positionAmt": "0.027",
            "entryPrice": "3678.91",
            "markPrice": "3687.58397287",
            "unRealizedProfit": "0.23419727",
            "liquidationPrice": "3403.07174241",
            "leverage": "125",
            "positionSide": "LONG",
            "updateTime": "1753408935028",
            "maxNotionalValue": "300000.0",
            "notional": "99.56476727",
            "breakEvenPrice": "3679.645782",
            "amount": 0.001,
            "quote": "USDT"
        }

        self.ufutures_http_position = {
            "symbol": "BTCUSDT",
            "positionSide": "LONG",
            "positionAmt": "0.003",
            "entryPrice": "116045.7333333",
            "breakEvenPrice": "116068.94248",
            "markPrice": "115069.90000000",
            "unRealizedProfit": "-2.92749999",
            "liquidationPrice": "114051.45165325",
            "isolatedMargin": "0",
            "notional": "345.20970000",
            "marginAsset": "USDT",
            "isolatedWallet": "0",
            "initialMargin": "3.45209700",
            "maintMargin": "1.38083880",
            "positionInitialMargin": "3.45209700",
            "openOrderInitialMargin": "0",
            "adl": "2",
            "bidNotional": "0",
            "askNotional": "0",
            "updateTime": "1753415811494",
            "amount": 0.001,
            "quote": "USDT"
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

    def _build_test_position(self, position_data, market_type, is_pm=False):
        """构建测试持仓对象"""
        meta = self.pm_meta.copy() if is_pm else self.classic_meta.copy()
        meta["market_type"] = market_type

        return Position.build_message(
            clazz=Position,
            info=[position_data],
            topic=MessageTopic.BINANCE_POSITION_TOPIC,
            account_name=meta["acc"],
            is_profile_margin=is_pm,
            type=market_type
        )

    def _assert_common_fields(self, parsed, source, is_pm=False):
        """验证持仓通用字段"""
        # 基础信息字段
        expected_name = self.pm_meta["acc"] if is_pm else self.classic_meta["acc"]
        self.assertEqual(parsed.name, expected_name)
        self.assertEqual(parsed.exchange, ExchangeName.BINANCE.value)
        self.assertEqual(parsed.market_type, MarketType.UFUTURES.value)

        # 资产信息字段
        symbol = source["symbol"]
        quote_asset = source["quote"]
        base_asset = symbol.replace(quote_asset, '')
        self.assertEqual(parsed.base_asset, base_asset)
        self.assertEqual(parsed.quote_asset, quote_asset)

        # 持仓信息字段
        self.assertEqual(float(parsed.quantity), float(source["positionAmt"]))
        self.assertEqual(float(parsed.average_price), float(source["entryPrice"]))
        self.assertEqual(float(parsed.unrealized_pnl), float(source["unRealizedProfit"]))
        self.assertEqual(float(parsed.liquidation_price), float(source["liquidationPrice"]))
        self.assertEqual(parsed.position_side, source["positionSide"])
        self.assertEqual(parsed.dimension, "Quantity")

        # 时间字段
        self.assertEqual(parsed.ts, int(source["updateTime"]))
        self.assertEqual(parsed.c_time, int(source["updateTime"]))
        self.assertEqual(parsed.u_time, int(source["updateTime"]))

        # 计算字段
        expected_contract_size = float(source["positionAmt"]) / source["amount"]
        self.assertEqual(parsed.contract_size, expected_contract_size)

        # 原始信息
        self.assertEqual(json.loads(parsed.info), source)

    def test_pm_ufutures_http_position_full_fields(self):
        """PM账号UFUTURES市场HTTP持仓全字段验证"""
        position = self._build_test_position(
            self.pm_ufutures_http_position,
            MarketType.UFUTURES.value,
            is_pm=True
        )
        result = position.parse()
        self.assertEqual(len(result), 1)
        parsed = result[0]
        source = self.pm_ufutures_http_position

        # 通用字段验证
        self._assert_common_fields(parsed, source, is_pm=True)

        # 特定验证
        self.assertEqual(parsed.base_asset, "ETH")
        self.assertEqual(float(parsed.quantity), 0.027)
        self.assertEqual(float(parsed.average_price), 3678.91)
        self.assertGreater(float(parsed.unrealized_pnl), 0)  # 盈利状态

    def test_classic_ufutures_http_position_full_fields(self):
        """经典账号UFUTURES市场HTTP持仓全字段验证"""
        position = self._build_test_position(
            self.ufutures_http_position,
            MarketType.UFUTURES.value
        )
        result = position.parse()
        self.assertEqual(len(result), 1)
        parsed = result[0]
        source = self.ufutures_http_position

        # 通用字段验证
        self._assert_common_fields(parsed, source)

        # 特定验证
        self.assertEqual(parsed.base_asset, "BTC")
        self.assertEqual(float(parsed.quantity), 0.003)
        self.assertEqual(float(parsed.average_price), 116045.7333333)
        self.assertLess(float(parsed.unrealized_pnl), 0)  # 亏损状态

    def test_pm_ufutures_http_position(self):
        """测试PM账号UFUTURES市场HTTP持仓解析"""
        position = self._build_test_position(
            self.pm_ufutures_http_position,
            MarketType.UFUTURES.value,
            is_pm=True
        )
        result = position.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.pm_ufutures_http_position, is_pm=True)
        self.assertEqual(parsed.position_side, "LONG")

    def test_classic_ufutures_http_position(self):
        """测试经典账号UFUTURES市场HTTP持仓解析"""
        position = self._build_test_position(
            self.ufutures_http_position,
            MarketType.UFUTURES.value
        )
        result = position.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.ufutures_http_position)
        self.assertEqual(parsed.position_side, "LONG")

    def test_unsupported_market_type(self):
        """测试不支持的市场类型"""
        position = self._build_test_position(
            self.ufutures_http_position,
            MarketType.SPOT.value  # SPOT市场不支持持仓
        )
        result = position.parse()
        self.assertEqual(len(result), 0)

    def test_short_position(self):
        """测试空头仓位"""
        test_data = {
            "symbol": "ETHUSDT",
            "positionAmt": "-0.015",  # 负值表示空头
            "entryPrice": "3680.50",
            "markPrice": "3675.25",
            "unRealizedProfit": "0.07875",
            "liquidationPrice": "3890.20",
            "leverage": "100",
            "positionSide": "SHORT",
            "updateTime": "1753408935028",
            "amount": 0.001,
            "quote": "USDT"
        }

        position = self._build_test_position(
            test_data,
            MarketType.UFUTURES.value,
            is_pm=True
        )
        result = position.parse()
        parsed = result[0]
        self.assertEqual(parsed.position_side, "SHORT")
        self.assertEqual(float(parsed.quantity), -0.015)

    def test_zero_position(self):
        """测试零仓位"""
        test_data = {
            "symbol": "ETHUSDT",
            "positionAmt": "0",  # 零仓位
            "entryPrice": "0",
            "markPrice": "3687.58",
            "unRealizedProfit": "0",
            "liquidationPrice": "0",
            "leverage": "125",
            "positionSide": "BOTH",
            "updateTime": "1753408935028",
            "amount": 0.001,
            "quote": "USDT"
        }

        position = self._build_test_position(
            test_data,
            MarketType.UFUTURES.value
        )
        result = position.parse()
        parsed = result[0]
        self.assertEqual(float(parsed.quantity), 0)
        self.assertEqual(float(parsed.unrealized_pnl), 0)

    def test_multiple_positions(self):
        """测试多个仓位记录"""
        test_data = [
            self.pm_ufutures_http_position,
            {
                "symbol": "BTCUSDT",
                "positionSide": "SHORT",
                "positionAmt": "-0.002",
                "entryPrice": "115000.00",
                "markPrice": "115500.00",
                "unRealizedProfit": "-1.00",
                "liquidationPrice": "120000.00",
                "updateTime": "1753415811494",
                "amount": 0.001,
                "quote": "USDT"
            }
        ]

        position = Position.build_message(
            clazz=Position,
            info=test_data,
            topic=MessageTopic.BINANCE_POSITION_TOPIC,
            account_name=self.pm_meta["acc"],
            is_profile_margin=True,
            type=MarketType.UFUTURES.value
        )

        result = position.parse()
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].base_asset, "ETH")
        self.assertEqual(result[1].base_asset, "BTC")
        self.assertEqual(result[0].position_side, "LONG")
        self.assertEqual(result[1].position_side, "SHORT")


if __name__ == '__main__':
    unittest.main()