import json
import unittest
from quantguard.exchange.binance.parser.ledger import Ledger
from quantguard.common.enums import MarketType, LedgerType, ExchangeName, MessageTopic

class TestLedgerParser(unittest.TestCase):

    def setUp(self):
        self.pm_spot_http_ledger = {"symbol": "ETHUSDT", "id": "2652387880", "orderId": "33026474566", "orderListId": "-1", "price": "3639.00000000", "qty": "0.00150000", "quoteQty": "5.45850000", "commission": "0.00545850", "commissionAsset": "USDT", "time": "1753362333923", "isBuyer": False, "isMaker": False, "isBestMatch": True}
        self.pm_spot_ws_ledger = {'e': 'executionReport', 'E': 1753362333923, 's': 'ETHUSDT', 'c': 'web_35987fd5189b4414bba6fb5225f4e357', 'S': 'SELL', 'o': 'MARKET', 'f': 'GTC', 'q': '0.00150000', 'p': '0.00000000', 'P': '0.00000000', 'F': '0.00000000', 'g': -1, 'C': '', 'x': 'TRADE', 'X': 'FILLED', 'r': 'NONE', 'i': 33026474566, 'l': '0.00150000', 'z': '0.00150000', 'L': '3639.00000000', 'n': '0.00545850', 'N': 'USDT', 'T': 1753362333923, 't': 2652387880, 'I': 69343993161, 'w': False, 'm': False, 'M': True, 'O': 1753362333923, 'Z': '5.45850000', 'Y': '5.45850000', 'Q': '0.00000000', 'W': 1753362333923, 'V': 'EXPIRE_MAKER', 'amount': 0.0001, 'quote': 'USDT'}
        self.pm_ufutures_http_ledger = {"symbol": "ETHUSDT", "id": "6039614067", "orderId": "8389765924822506912", "side": "SELL", "price": "3643.77", "qty": "0.006", "realizedPnl": "0", "quoteQty": "21.86262", "commission": "0.00437252", "commissionAsset": "USDT", "time": "1753359158201", "positionSide": "SHORT", "maker": True, "buyer": False}
        self.pm_ufutures_ws_ledger = {'s': 'ETHUSDT', 'c': 'web_usdt_h7drdgqxjfrwuyba0n3i0x1', 'S': 'BUY', 'o': 'LIMIT', 'f': 'GTC', 'q': '0.006', 'p': '3694.99', 'ap': '3694.99000', 'sp': '0', 'x': 'TRADE', 'X': 'FILLED', 'i': 8389765924140965127, 'l': '0.002', 'z': '0.006', 'L': '3694.99', 'n': '0.00147799', 'N': 'USDT', 'T': 1753253950700, 't': 6030264896, 'b': '0', 'a': '0', 'm': True, 'R': False, 'ps': 'LONG', 'rp': '0', 'V': 'EXPIRE_MAKER', 'pm': 'QUEUE', 'gtd': 0, 'amount': 0.001, 'quote': 'USDT'}
        self.pm_margin_http_ledger = {"symbol": "ETHUSDT", "id": "2652309789", "orderId": "33025085719", "price": "3625.91000000", "qty": "0.00160000", "quoteQty": "5.80145600", "commission": "0.00000160", "commissionAsset": "ETH", "time": "1753360550536", "isBuyer": True, "isMaker": False, "isBestMatch": True}
        self.pm_margin_ws_ledger = {'e': 'executionReport', 'E': 1753360550537, 's': 'ETHUSDT', 'c': 'web_b1787c5d3c2d421ab712a5f8e1f75565', 'S': 'BUY', 'o': 'LIMIT', 'f': 'GTC', 'q': '0.00160000', 'p': '3632.57000000', 'P': '0.00000000', 'g': -1, 'x': 'TRADE', 'X': 'FILLED', 'i': 33025085719, 'l': '0.00160000', 'z': '0.00160000', 'L': '3625.91000000', 'n': '0.00000160', 'N': 'ETH', 'T': 1753360550536, 't': 2652309789, 'w': False, 'm': False, 'O': 1753360550536, 'Z': '5.80145600', 'Y': '5.80145600', 'V': 'EXPIRE_MAKER', 'I': 2139121120775, 'amount': 0.001, 'quote': 'USDT'}
        self.spot_http_ledger = {'symbol': 'ETHUSDT', 'id': '2655458340', 'orderId': '33071231003', 'orderListId': '-1', 'price': '3634.32000000', 'qty': '0.00140000', 'quoteQty': '5.08804800', 'commission': '0.00508805', 'commissionAsset': 'USDT', 'time': '1753423159430', 'isBuyer': False, 'isMaker': False, 'isBestMatch': True}
        self.spot_ws_ledger = {'e': 'executionReport', 'E': 1753423050435, 's': 'ETHUSDT', 'c': 'web_c7a0c774abd44feea2a00cf8800af2a0', 'S': 'BUY', 'o': 'MARKET', 'f': 'GTC', 'q': '0.00150000', 'p': '0.00000000', 'P': '0.00000000', 'F': '0.00000000', 'g': -1, 'C': '', 'x': 'TRADE', 'X': 'FILLED', 'r': 'NONE', 'i': 33071160779, 'l': '0.00150000', 'z': '0.00150000', 'L': '3636.11000000', 'n': '0.00000150', 'N': 'ETH', 'T': 1753423050434, 't': 2655453861, 'I': 69437513590, 'w': False, 'm': False, 'M': True, 'O': 1753423050434, 'Z': '5.45416500', 'Y': '5.45416500', 'Q': '5.81414400', 'W': 1753423050434, 'V': 'EXPIRE_MAKER', 'amount': 0.0001, 'quote': 'USDT'}
        self.ufutures_http_ledger = {"symbol": "ETHUSDT", "id": "6046605287", "orderId": "8389765925295113454", "side": "BUY", "price": "3626.24", "qty": "0.006", "realizedPnl": "0", "quoteQty": "21.75744", "commission": "0.00435148", "commissionAsset": "USDT", "time": "1753424100384", "positionSide": "LONG", "maker": True, "buyer": True}
        self.ufutures_ws_ledger = {'s': 'ETHUSDT', 'c': 'web_usdt_8w4mncu4idbrug7awglqskc', 'S': 'BUY', 'o': 'LIMIT', 'f': 'GTC', 'q': '0.006', 'p': '3626.24', 'ap': '3626.24', 'sp': '0', 'x': 'TRADE', 'X': 'FILLED', 'i': 8389765925295113454, 'l': '0.006', 'z': '0.006', 'L': '3626.24', 'n': '0.00435148', 'N': 'USDT', 'T': 1753424100384, 't': 6046605287, 'b': '0', 'a': '0', 'm': True, 'R': False, 'wt': 'CONTRACT_PRICE', 'ot': 'LIMIT', 'ps': 'LONG', 'cp': False, 'rp': '0', 'pP': False, 'si': 0, 'ss': 0, 'V': 'EXPIRE_MAKER', 'pm': 'QUEUE', 'gtd': 0, 'amount': 0.001, 'quote': 'USDT'}
        self.margin_http_ledger = {'symbol': 'ETHUSDT', 'id': '2655473594', 'orderId': '33071486831', 'price': '3616.01', 'qty': '0.0015', 'quoteQty': '5.424015', 'commission': '0.0000015', 'commissionAsset': 'ETH', 'time': '1753423590770', 'isBuyer': True, 'isMaker': False, 'isBestMatch': True, 'isIsolated': False}
        self.margin_ws_ledger = {'e': 'executionReport', 'E': 1753423590771, 's': 'ETHUSDT', 'c': 'web_99a92e68e1c9473abbb54fd385ced13d', 'S': 'BUY', 'o': 'LIMIT', 'f': 'GTC', 'q': '0.00150000', 'p': '3616.85000000', 'P': '0.00000000', 'F': '0.00000000', 'g': -1, 'C': '', 'x': 'TRADE', 'X': 'FILLED', 'r': 'NONE', 'i': 33071486831, 'l': '0.00150000', 'z': '0.00150000', 'L': '3616.01000000', 'n': '0.00000150', 'N': 'ETH', 'T': 1753423590770, 't': 2655473594, 'I': 69438193241, 'w': False, 'm': False, 'M': True, 'O': 1753423590770, 'Z': '5.42401500', 'Y': '5.42401500', 'Q': '0.00000000', 'W': 1753423590770, 'V': 'EXPIRE_MAKER', 'amount': 0.0001, 'quote': 'USDT'}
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


    def _build_test_ledger(self, ledger_data, market_type, is_pm=False, is_http=True):
        """构建测试账本对象"""
        meta = self.pm_meta.copy() if is_pm else self.classic_meta.copy()
        meta["market_type"] = market_type

        topic = MessageTopic.BINANCE_LEDGER_TOPIC if is_http else MessageTopic.WS_BINANCE_TRADES_TOPIC

        return Ledger.build_message(
            clazz=Ledger,
            info=[ledger_data],
            topic=topic,
            account_name=meta["acc"],
            is_profile_margin=is_pm,
            type=market_type
        )

    def _assert_common_fields(self, parsed, source, is_pm=False, is_http=True):
        """验证账本通用字段"""
        # 基础信息字段
        expected_name = self.pm_meta["acc"] if is_pm else self.classic_meta["acc"]
        self.assertEqual(parsed.name, expected_name)
        self.assertEqual(parsed.exchange, ExchangeName.BINANCE.value)

        # 资产信息字段
        symbol = source.get("symbol") or source.get("s")
        self.assertEqual(parsed.symbol, symbol)

        # 手续费资产
        if is_http:
            asset = source.get("commissionAsset")
        else:
            asset = source.get("N")
        self.assertEqual(parsed.asset, asset)

        # 账本标识字段
        if is_http:
            trade_id = str(source.get("id"))
        else:
            trade_id = str(source.get("t"))
        self.assertEqual(str(parsed.trade_id), trade_id)

        order_id = str(source.get("orderId") if is_http else source.get("i"))
        self.assertEqual(str(parsed.order_id), order_id)

        # 账目类型验证
        self.assertIn(parsed.ledger_type, [LedgerType.COMMISSION_FEE.value, LedgerType.TRADE_PNL.value])

        # 金额字段验证
        if parsed.ledger_type == LedgerType.COMMISSION_FEE.value:
            amount = source.get("commission") if is_http else source.get("n")
        else:
            amount = source.get("realizedPnl") if is_http else source.get("rp")
        self.assertEqual(float(parsed.amount), float(amount))

        # 时间字段
        if is_http:
            time_field = source.get("time")
        else:
            time_field = source.get("T")
        self.assertEqual(int(parsed.ts), int(time_field))
        self.assertEqual(int(parsed.c_time), int(time_field))
        self.assertEqual(int(parsed.u_time), int(time_field))

        # 原始信息
        self.assertEqual(json.loads(parsed.info), source)

    def test_pm_spot_http_ledger_full_fields(self):
        """PM账号SPOT市场HTTP账本全字段验证"""
        ledger = self._build_test_ledger(self.pm_spot_http_ledger, MarketType.SPOT.value, is_pm=True)
        result = ledger.parse()
        self.assertEqual(len(result), 1)  # SPOT只有手续费记录
        parsed = result[0]
        source = self.pm_spot_http_ledger

        # 通用字段验证
        self._assert_common_fields(parsed, source, is_pm=True)

        # SPOT特有验证
        self.assertEqual(parsed.market_type, MarketType.SPOT.value)
        self.assertEqual(parsed.ledger_type, LedgerType.COMMISSION_FEE.value)
        self.assertEqual(parsed.asset, "USDT")
        self.assertEqual(float(parsed.amount), 0.00545850)

    def test_pm_ufutures_http_ledger_full_fields(self):
        """PM账号UFUTURES市场HTTP账本全字段验证"""
        ledger = self._build_test_ledger(self.pm_ufutures_http_ledger, MarketType.UFUTURES.value, is_pm=True)
        result = ledger.parse()
        self.assertEqual(len(result), 2)  # UFUTURES有手续费和盈亏两条记录

        # 验证手续费记录
        commission = result[0]
        self._assert_common_fields(commission, self.pm_ufutures_http_ledger, is_pm=True)
        self.assertEqual(commission.ledger_type, LedgerType.COMMISSION_FEE.value)
        self.assertEqual(float(commission.amount), 0.00437252)

        # 验证盈亏记录
        pnl = result[1]
        self._assert_common_fields(pnl, self.pm_ufutures_http_ledger, is_pm=True)
        self.assertEqual(pnl.ledger_type, LedgerType.TRADE_PNL.value)
        self.assertEqual(float(pnl.amount), 0)

    def test_pm_margin_ws_ledger_full_fields(self):
        """PM账号MARGIN市场WS账本全字段验证"""
        ledger = self._build_test_ledger(self.pm_margin_ws_ledger, MarketType.MARGIN.value, is_pm=True, is_http=False)
        result = ledger.parse()
        self.assertEqual(len(result), 1)  # MARGIN只有手续费记录
        parsed = result[0]
        source = self.pm_margin_ws_ledger

        # 通用字段验证
        self._assert_common_fields(parsed, source, is_pm=True, is_http=False)

        # MARGIN特有验证
        self.assertEqual(parsed.market_type, MarketType.MARGIN.value)
        self.assertEqual(parsed.ledger_type, LedgerType.COMMISSION_FEE.value)
        self.assertEqual(parsed.asset, "ETH")
        self.assertEqual(float(parsed.amount), 0.00000160)

    def test_classic_ufutures_ws_ledger_full_fields(self):
        """经典账号UFUTURES市场WS账本全字段验证"""
        ledger = self._build_test_ledger(self.ufutures_ws_ledger, MarketType.UFUTURES.value, is_http=False)
        result = ledger.parse()
        self.assertEqual(len(result), 2)  # UFUTURES有手续费和盈亏两条记录

        # 验证手续费记录
        commission = result[0]
        self._assert_common_fields(commission, self.ufutures_ws_ledger, is_http=False)
        self.assertEqual(commission.ledger_type, LedgerType.COMMISSION_FEE.value)
        self.assertEqual(float(commission.amount), 0.00435148)

        # 验证盈亏记录
        pnl = result[1]
        self._assert_common_fields(pnl, self.ufutures_ws_ledger, is_http=False)
        self.assertEqual(pnl.ledger_type, LedgerType.TRADE_PNL.value)
        self.assertEqual(float(pnl.amount), 0)

    # PM账号测试
    def test_pm_spot_http_ledger(self):
        """测试PM账号SPOT市场HTTP账本解析"""
        ledger = self._build_test_ledger(self.pm_spot_http_ledger, MarketType.SPOT.value, is_pm=True)
        result = ledger.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.pm_spot_http_ledger, is_pm=True)
        self.assertEqual(parsed.market_id, f"binance_{self.pm_spot_http_ledger['id']}")

    def test_pm_spot_ws_ledger(self):
        """测试PM账号SPOT市场WS账本解析"""
        ledger = self._build_test_ledger(self.pm_spot_ws_ledger, MarketType.SPOT.value, is_pm=True, is_http=False)
        result = ledger.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.pm_spot_ws_ledger, is_pm=True, is_http=False)
        self.assertEqual(str(parsed.order_id), str(self.pm_spot_ws_ledger["i"]))

    def test_pm_ufutures_http_ledger(self):
        """测试PM账号UFUTURES市场HTTP账本解析"""
        ledger = self._build_test_ledger(self.pm_ufutures_http_ledger, MarketType.UFUTURES.value, is_pm=True)
        result = ledger.parse()

        # 检查两条记录
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].ledger_type, LedgerType.COMMISSION_FEE.value)
        self.assertEqual(result[1].ledger_type, LedgerType.TRADE_PNL.value)

    def test_pm_ufutures_ws_ledger(self):
        """测试PM账号UFUTURES市场WS账本解析"""
        ledger = self._build_test_ledger(self.pm_ufutures_ws_ledger, MarketType.UFUTURES.value, is_pm=True,
                                         is_http=False)
        result = ledger.parse()

        self.assertEqual(len(result), 2)
        self.assertEqual(float(result[0].amount), 0.00147799)  # 手续费
        self.assertEqual(float(result[1].amount), 0)  # 盈亏

    def test_pm_margin_http_ledger(self):
        """测试PM账号MARGIN市场HTTP账本解析"""
        ledger = self._build_test_ledger(self.pm_margin_http_ledger, MarketType.MARGIN.value, is_pm=True)
        result = ledger.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.pm_margin_http_ledger, is_pm=True)
        self.assertEqual(parsed.asset, "ETH")

    def test_pm_margin_ws_ledger(self):
        """测试PM账号MARGIN市场WS账本解析"""
        ledger = self._build_test_ledger(self.pm_margin_ws_ledger, MarketType.MARGIN.value, is_pm=True, is_http=False)
        result = ledger.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.pm_margin_ws_ledger, is_pm=True, is_http=False)
        self.assertEqual(str(parsed.trade_id), str(self.pm_margin_ws_ledger["t"]))

    # 经典账号测试
    def test_classic_spot_http_ledger(self):
        """测试经典账号SPOT市场HTTP账本解析"""
        ledger = self._build_test_ledger(self.spot_http_ledger, MarketType.SPOT.value)
        result = ledger.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.spot_http_ledger)
        self.assertEqual(float(parsed.amount), 0.00508805)

    def test_classic_spot_ws_ledger(self):
        """测试经典账号SPOT市场WS账本解析"""
        ledger = self._build_test_ledger(self.spot_ws_ledger, MarketType.SPOT.value, is_http=False)
        result = ledger.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.spot_ws_ledger, is_http=False)
        self.assertEqual(parsed.asset, "ETH")  # WS中佣金资产为ETH

    def test_classic_ufutures_http_ledger(self):
        """测试经典账号UFUTURES市场HTTP账本解析"""
        ledger = self._build_test_ledger(self.ufutures_http_ledger, MarketType.UFUTURES.value)
        result = ledger.parse()

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].ledger_type, LedgerType.COMMISSION_FEE.value)
        self.assertEqual(result[1].ledger_type, LedgerType.TRADE_PNL.value)

    def test_classic_ufutures_ws_ledger(self):
        """测试经典账号UFUTURES市场WS账本解析"""
        ledger = self._build_test_ledger(self.ufutures_ws_ledger, MarketType.UFUTURES.value, is_http=False)
        result = ledger.parse()

        self.assertEqual(len(result), 2)
        self.assertEqual(float(result[0].amount), 0.00435148)  # 手续费
        self.assertEqual(float(result[1].amount), 0)  # 盈亏

    def test_classic_margin_http_ledger(self):
        """测试经典账号MARGIN市场HTTP账本解析"""
        ledger = self._build_test_ledger(self.margin_http_ledger, MarketType.MARGIN.value)
        result = ledger.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.margin_http_ledger)
        self.assertEqual(float(parsed.amount), 0.0000015)

    def test_classic_margin_ws_ledger(self):
        """测试经典账号MARGIN市场WS账本解析"""
        ledger = self._build_test_ledger(self.margin_ws_ledger, MarketType.MARGIN.value, is_http=False)
        result = ledger.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.margin_ws_ledger, is_http=False)
        self.assertEqual(parsed.asset, "ETH")

if __name__ == '__main__':
    unittest.main()












