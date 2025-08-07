import json
import unittest
from unittest.mock import patch
from datetime import datetime
from quantguard.exchange.binance.parser.order import Order
from quantguard.dao.order import Order as BaseOrder
from quantguard.common.enums import MarketType, DimensionEnum, ExchangeName, MessageTopic


class TestOrderParser(unittest.TestCase):

    def setUp(self):
        self.pm_spot_http_order = {"symbol": "ETHUSDT", "orderId": "33026474566", "orderListId": "-1",
                                   "clientOrderId": "web_35987fd5189b4414bba6fb5225f4e357", "price": "0.00000000",
                                   "origQty": "0.00150000", "executedQty": "0.00150000",
                                   "cummulativeQuoteQty": "5.45850000", "status": "FILLED", "timeInForce": "GTC",
                                   "type": "MARKET", "side": "SELL", "stopPrice": "0.00000000",
                                   "icebergQty": "0.00000000", "time": "1753362333923", "updateTime": "1753362333923",
                                   "isWorking": True, "workingTime": "1753362333923", "origQuoteOrderQty": "0.00000000",
                                   "selfTradePreventionMode": "EXPIRE_MAKER", "amount": 0.0001, "quote": "USDT"}
        self.pm_spot_ws_order = {'e': 'executionReport', 'E': 1753362333923, 's': 'ETHUSDT',
                                 'c': 'web_35987fd5189b4414bba6fb5225f4e357', 'S': 'SELL', 'o': 'MARKET', 'f': 'GTC',
                                 'q': '0.00150000', 'p': '0.00000000', 'P': '0.00000000', 'F': '0.00000000', 'g': -1,
                                 'C': '', 'x': 'TRADE', 'X': 'FILLED', 'r': 'NONE', 'i': 33026474566, 'l': '0.00150000',
                                 'z': '0.00150000', 'L': '3639.00000000', 'n': '0.00545850', 'N': 'USDT',
                                 'T': 1753362333923, 't': 2652387880, 'I': 69343993161, 'w': False, 'm': False,
                                 'M': True, 'O': 1753362333923, 'Z': '5.45850000', 'Y': '5.45850000', 'Q': '0.00000000',
                                 'W': 1753362333923, 'V': 'EXPIRE_MAKER', 'amount': 0.0001, 'quote': 'USDT'}
        self.pm_ufutures_http_order = {
            "orderId": "8389765924822211951",
            "symbol": "ETHUSDT",
            "status": "CANCELED",
            "clientOrderId": "web_usdt_nerktu6o1ww2jdg1dluk39n",
            "price": "3648.43",
            "avgPrice": "0.00000",
            "origQty": "0.006",
            "executedQty": "0.000",
            "cumQuote": "0.00000",
            "timeInForce": "GTC",
            "type": "LIMIT",
            "reduceOnly": False,
            "side": "SELL",
            "origType": "LIMIT",
            "time": "1753359104091",
            "updateTime": "1753359148410",
            "positionSide": "SHORT",
            "priceMatch": "QUEUE",
            "selfTradePreventionMode": "EXPIRE_MAKER",
            "goodTillDate": "0",
            "amount": 0.001,
            "quote": "USDT"
        }
        self.pm_ufutures_ws_order = {
            's': 'ETHUSDT',
            'c': 'web_usdt_h7drdgqxjfrwuyba0n3i0x1',
            'S': 'BUY',
            'o': 'LIMIT',
            'f': 'GTC',
            'q': '0.006',
            'p': '3694.99',
            'ap': '3694.99000',
            'sp': '0',
            'x': 'TRADE',
            'X': 'FILLED',
            'i': 8389765924140965127,
            'l': '0.002',
            'z': '0.006',
            'L': '3694.99',
            'n': '0.00147799',
            'N': 'USDT',
            'T': 1753253950700,
            't': 6030264896,
            'b': '0',
            'a': '0',
            'm': True,
            'R': False,
            'ps': 'LONG',
            'rp': '0',
            'V': 'EXPIRE_MAKER',
            'pm': 'QUEUE',
            'gtd': 0,
            'amount': 0.001,
            'quote': 'USDT'
        }
        self.pm_margin_http_order = {'symbol': 'ETHUSDT', 'orderId': '33025085719',
                                     'clientOrderId': 'web_b1787c5d3c2d421ab712a5f8e1f75565', 'price': '3632.57000000',
                                     'origQty': '0.00160000', 'executedQty': '0.00160000',
                                     'cummulativeQuoteQty': '5.80145600', 'status': 'FILLED', 'timeInForce': 'GTC',
                                     'type': 'LIMIT', 'side': 'BUY', 'stopPrice': '0.00000000',
                                     'icebergQty': '0.00000000', 'time': '1753360550536', 'updateTime': '1753360550536',
                                     'isWorking': True, 'accountId': '349710903',
                                     'selfTradePreventionMode': 'EXPIRE_MAKER', 'preventedMatchId': None,
                                     'preventedQuantity': None, 'amount': 0.0001, 'quote': 'USDT'}
        self.pm_margin_ws_order = {'e': 'executionReport', 'E': 1753360550537, 's': 'ETHUSDT',
                                   'c': 'web_b1787c5d3c2d421ab712a5f8e1f75565', 'S': 'BUY', 'o': 'LIMIT', 'f': 'GTC',
                                   'q': '0.00160000', 'p': '3632.57000000', 'P': '0.00000000', 'g': -1, 'x': 'TRADE',
                                   'X': 'FILLED', 'i': 33025085719, 'l': '0.00160000', 'z': '0.00160000',
                                   'L': '3625.91000000', 'n': '0.00000160', 'N': 'ETH', 'T': 1753360550536,
                                   't': 2652309789, 'w': False, 'm': False, 'O': 1753360550536, 'Z': '5.80145600',
                                   'Y': '5.80145600', 'V': 'EXPIRE_MAKER', 'I': 2139121120775, 'amount': 0.001,
                                   'quote': 'USDT'}
        self.spot_http_order = {'symbol': 'ETHUSDT', 'orderId': '33071231003', 'orderListId': '-1',
                                'clientOrderId': 'web_1ff50697e8f44fdab52ce22f33c7c045', 'price': '0.00000000',
                                'origQty': '0.00140000', 'executedQty': '0.00140000',
                                'cummulativeQuoteQty': '5.08804800', 'status': 'FILLED', 'timeInForce': 'GTC',
                                'type': 'MARKET', 'side': 'SELL', 'stopPrice': '0.00000000', 'icebergQty': '0.00000000',
                                'time': '1753423159430', 'updateTime': '1753423159430', 'isWorking': True,
                                'workingTime': '1753423159430', 'origQuoteOrderQty': '0.00000000',
                                'selfTradePreventionMode': 'EXPIRE_MAKER', 'amount': 0.0001, 'quote': 'USDT'}
        self.spot_ws_order = {'e': 'executionReport', 'E': 1753423050435, 's': 'ETHUSDT',
                              'c': 'web_c7a0c774abd44feea2a00cf8800af2a0', 'S': 'BUY', 'o': 'MARKET', 'f': 'GTC',
                              'q': '0.00150000', 'p': '0.00000000', 'P': '0.00000000', 'F': '0.00000000', 'g': -1,
                              'C': '', 'x': 'TRADE', 'X': 'FILLED', 'r': 'NONE', 'i': 33071160779, 'l': '0.00150000',
                              'z': '0.00150000', 'L': '3636.11000000', 'n': '0.00000150', 'N': 'ETH',
                              'T': 1753423050434, 't': 2655453861, 'I': 69437513590, 'w': False, 'm': False, 'M': True,
                              'O': 1753423050434, 'Z': '5.45416500', 'Y': '5.45416500', 'Q': '5.81414400',
                              'W': 1753423050434, 'V': 'EXPIRE_MAKER', 'amount': 0.0001, 'quote': 'USDT'}
        self.ufutures_http_order = {'orderId': '8389765925295113454', 'symbol': 'ETHUSDT', 'status': 'FILLED',
                                    'clientOrderId': 'web_usdt_8w4mncu4idbrug7awglqskc', 'price': '3626.24',
                                    'avgPrice': '3626.24000', 'origQty': '0.006', 'executedQty': '0.006',
                                    'cumQuote': '21.75744', 'timeInForce': 'GTC', 'type': 'LIMIT', 'reduceOnly': False,
                                    'closePosition': False, 'side': 'BUY', 'positionSide': 'LONG', 'stopPrice': '0',
                                    'workingType': 'CONTRACT_PRICE', 'priceMatch': 'QUEUE',
                                    'selfTradePreventionMode': 'EXPIRE_MAKER', 'goodTillDate': '0',
                                    'priceProtect': False, 'origType': 'LIMIT', 'time': '1753424099563',
                                    'updateTime': '1753424100384', 'amount': 0.001, 'quote': 'USDT'}
        self.ufutures_ws_order = {'s': 'ETHUSDT', 'c': 'web_usdt_8w4mncu4idbrug7awglqskc', 'S': 'BUY', 'o': 'LIMIT',
                                  'f': 'GTC', 'q': '0.006', 'p': '3626.24', 'ap': '3626.24', 'sp': '0', 'x': 'TRADE',
                                  'X': 'FILLED', 'i': 8389765925295113454, 'l': '0.006', 'z': '0.006', 'L': '3626.24',
                                  'n': '0.00435148', 'N': 'USDT', 'T': 1753424100384, 't': 6046605287, 'b': '0',
                                  'a': '0', 'm': True, 'R': False, 'wt': 'CONTRACT_PRICE', 'ot': 'LIMIT', 'ps': 'LONG',
                                  'cp': False, 'rp': '0', 'pP': False, 'si': 0, 'ss': 0, 'V': 'EXPIRE_MAKER',
                                  'pm': 'QUEUE', 'gtd': 0, 'amount': 0.001, 'quote': 'USDT'}
        self.margin_http_order = {'symbol': 'ETHUSDT', 'orderId': '33071486831',
                                  'clientOrderId': 'web_99a92e68e1c9473abbb54fd385ced13d', 'price': '3616.85',
                                  'origQty': '0.0015', 'executedQty': '0.0015', 'cummulativeQuoteQty': '5.424015',
                                  'status': 'FILLED', 'timeInForce': 'GTC', 'type': 'LIMIT', 'side': 'BUY',
                                  'stopPrice': '0', 'icebergQty': '0', 'time': '1753423590770',
                                  'updateTime': '1753423590770', 'isWorking': True, 'isIsolated': False,
                                  'selfTradePreventionMode': 'EXPIRE_MAKER', 'amount': 0.0001, 'quote': 'USDT'}
        self.margin_ws_order = {'e': 'executionReport', 'E': 1753423590771, 's': 'ETHUSDT',
                                'c': 'web_99a92e68e1c9473abbb54fd385ced13d', 'S': 'BUY', 'o': 'LIMIT', 'f': 'GTC',
                                'q': '0.00150000', 'p': '3616.85000000', 'P': '0.00000000', 'F': '0.00000000', 'g': -1,
                                'C': '', 'x': 'TRADE', 'X': 'FILLED', 'r': 'NONE', 'i': 33071486831, 'l': '0.00150000',
                                'z': '0.00150000', 'L': '3616.01000000', 'n': '0.00000150', 'N': 'ETH',
                                'T': 1753423590770, 't': 2655473594, 'I': 69438193241, 'w': False, 'm': False,
                                'M': True, 'O': 1753423590770, 'Z': '5.42401500', 'Y': '5.42401500', 'Q': '0.00000000',
                                'W': 1753423590770, 'V': 'EXPIRE_MAKER', 'amount': 0.0001, 'quote': 'USDT'}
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

    def _build_test_order(self, order_data, market_type, is_pm=False, is_http=True):
        """构建测试订单对象"""
        meta = self.pm_meta.copy() if is_pm else self.classic_meta.copy()
        meta["market_type"] = market_type

        topic = MessageTopic.BINANCE_ORDERS_TOPIC if is_http else MessageTopic.WS_BINANCE_ORDERS_TOPIC

        return Order.build_message(
            clazz=Order,
            info=[order_data],
            topic=topic,
            account_name=meta["acc"],
            is_profile_margin=is_pm,
            type=market_type
        )

    def _assert_quantity_fields(self, parsed, source):
        """统一处理数量字段的比较"""
        # 获取原始数据中的数量值
        orig_qty = float(source.get("origQty") or source.get("q"))
        exec_qty = float(source.get("executedQty") or source.get("z"))

        # 比较前去除尾部多余的0
        self.assertEqual(float(parsed.origin_quantity), orig_qty)
        self.assertEqual(float(parsed.total_filled_quantity), exec_qty)

    def _assert_common_fields(self, parsed, source, is_pm=False, is_http=True):
        """验证订单通用字段"""
        # 基础信息字段
        expected_name = self.pm_meta["acc"] if is_pm else self.classic_meta["acc"]
        self.assertEqual(parsed.name, expected_name)
        self.assertEqual(parsed.exchange, ExchangeName.BINANCE.value)

        # 资产信息字段
        symbol = source.get("symbol") or source.get("s")
        self.assertEqual(parsed.base_asset, symbol.replace("USDT", ""))
        self.assertEqual(parsed.quote_asset, "USDT")

        # 订单标识字段
        order_id = str(source.get("orderId") or source.get("i"))
        self.assertEqual(str(parsed.market_order_id), order_id)
        client_id = source.get("clientOrderId") or source.get("c")
        self.assertEqual(parsed.custom_order_id, client_id)

        # 使用统一方法比较数量字段
        self._assert_quantity_fields(parsed, source)

        # 时间字段
        if is_pm:
            time_field = source.get("time") or source.get("T")
        else:
            if not is_http:
                time_field = source.get("O") or source.get("T")
            else:
                time_field = (source.get("workingTime") or source.get("time"))
        self.assertEqual(int(parsed.c_time), int(time_field))

        # 状态字段
        status = source.get("status") or source.get("X")
        self.assertIn(parsed.order_state, ["open", "closed", "canceled", "rejected", "expired"])
        self.assertIsNotNone(parsed.reduce_only)
        # 原始信息
        self.assertEqual(json.loads(parsed.info), source)

    def test_classic_ufutures_ws_order_full_fields(self):
        """经典账号UFUTURES市场WS订单全字段验证"""
        order = self._build_test_order(self.ufutures_ws_order, MarketType.UFUTURES.value, is_http=False)
        result = order.parse()
        self.assertEqual(len(result), 1)
        parsed = result[0]
        source = self.ufutures_ws_order

        # 通用字段验证
        self._assert_common_fields(parsed, source,is_http=False)

        # UFUTURES特有字段验证
        self.assertEqual(parsed.market_type, MarketType.UFUTURES.value)
        self.assertEqual(parsed.order_side, "buy")
        self.assertEqual(parsed.order_type, "limit")
        self.assertEqual(parsed.operation, "open")  # BUY + LONG
        self.assertEqual(parsed.reduce_only, False)

        # 价格字段验证
        self.assertEqual(parsed.origin_price, source["p"])
        self.assertEqual(parsed.total_average_price, source["ap"])

        # 手续费字段
        self.assertEqual(parsed.commission, source["n"])

        # 时间字段
        self.assertEqual(parsed.c_time, int(source["T"]))
        self.assertEqual(parsed.u_time, int(source["T"]))  # WS订单u_time与c_time相同

    def test_pm_spot_http_order_full_fields(self):
        """PM账号SPOT市场HTTP订单全字段验证"""
        order = self._build_test_order(self.pm_spot_http_order, MarketType.SPOT.value, is_pm=True)
        result = order.parse()
        parsed = result[0]
        source = self.pm_spot_http_order

        # 通用字段验证
        self._assert_common_fields(parsed, source, is_pm=True)

        # SPOT特有字段验证
        self.assertEqual(parsed.market_type, MarketType.SPOT.value)
        self.assertEqual(parsed.order_side, "sell")
        self.assertEqual(parsed.order_type, "market")
        self.assertEqual(parsed.order_time_in_force, "GTC")
        self.assertEqual(parsed.dimension, DimensionEnum.QUANTITY.value)

        # 价格字段验证
        self.assertEqual(parsed.origin_price, "0.00000000")
        expected_avg = float(source["cummulativeQuoteQty"]) / float(source["executedQty"])
        self.assertEqual(parsed.total_average_price, expected_avg)

        # 计算字段验证
        self.assertEqual(parsed.contract_size, float(source["origQty"]) / source["amount"])
        self.assertEqual(parsed.reduce_only, 0 if source["side"].lower() == "buy" else 1)

    def test_pm_ufutures_ws_order_full_fields(self):
        """PM账号UFUTURES市场WS订单全字段验证"""
        order = self._build_test_order(self.pm_ufutures_ws_order, MarketType.UFUTURES.value, is_pm=True, is_http=False)
        result = order.parse()
        parsed = result[0]
        source = self.pm_ufutures_ws_order

        # 通用字段验证
        self._assert_common_fields(parsed, source, is_pm=True)

        # UFUTURES特有字段验证
        self.assertEqual(parsed.market_type, MarketType.UFUTURES.value)
        self.assertEqual(parsed.order_side, "buy")
        self.assertEqual(parsed.order_type, "limit")
        self.assertEqual(parsed.operation, "open")
        self.assertEqual(parsed.reduce_only, False)

        # 价格字段验证
        self.assertEqual(parsed.origin_price, source["p"])
        self.assertEqual(parsed.total_average_price, source["ap"])

        # 手续费字段
        self.assertEqual(parsed.commission, source["n"])

    def test_classic_margin_http_order_full_fields(self):
        """经典账号MARGIN市场HTTP订单全字段验证"""
        order = self._build_test_order(self.margin_http_order, MarketType.MARGIN.value)
        result = order.parse()
        parsed = result[0]
        source = self.margin_http_order

        # 通用字段验证
        self._assert_common_fields(parsed, source)

        # MARGIN特有字段验证
        self.assertEqual(parsed.market_type, MarketType.MARGIN.value)
        self.assertEqual(parsed.order_side, "buy")
        self.assertEqual(parsed.order_type, "limit")
        self.assertEqual(parsed.order_time_in_force, "GTC")

        # 价格字段验证
        self.assertEqual(parsed.origin_price, source["price"])
        expected_avg = float(source["cummulativeQuoteQty"]) / float(source["executedQty"])
        self.assertEqual(parsed.total_average_price, expected_avg)

    # PM账号测试
    def test_pm_spot_http_order(self):
        """测试PM账号SPOT市场HTTP订单解析"""
        order = self._build_test_order(self.pm_spot_http_order, MarketType.SPOT.value, is_pm=True)
        result = order.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.pm_spot_http_order, is_pm=True)
        self.assertEqual(parsed.order_side, "sell")
        self.assertEqual(parsed.order_type, "market")
        self.assertEqual(parsed.reduce_only, 1)

    def test_pm_spot_ws_order(self):
        """测试PM账号SPOT市场WS订单解析"""
        order = self._build_test_order(self.pm_spot_ws_order, MarketType.SPOT.value, is_pm=True, is_http=False)
        result = order.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.pm_spot_ws_order, is_pm=True, is_http=False)
        self.assertEqual(parsed.order_side, "sell")
        self.assertEqual(parsed.commission, "0.00545850")

    def test_pm_ufutures_http_order(self):
        """测试PM账号UFUTURES市场HTTP订单解析"""
        order = self._build_test_order(self.pm_ufutures_http_order, MarketType.UFUTURES.value, is_pm=True)
        result = order.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.pm_ufutures_http_order, is_pm=True)
        self.assertEqual(parsed.operation, "open")  # SELL + SHORT

    def test_pm_ufutures_ws_order(self):
        """测试PM账号UFUTURES市场WS订单解析"""
        order = self._build_test_order(self.pm_ufutures_ws_order, MarketType.UFUTURES.value, is_pm=True, is_http=False)
        result = order.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.pm_ufutures_ws_order, is_pm=True, is_http=False)
        self.assertEqual(parsed.operation, "open")  # BUY + LONG

    def test_pm_margin_http_order(self):
        """测试PM账号MARGIN市场HTTP订单解析"""
        order = self._build_test_order(self.pm_margin_http_order, MarketType.MARGIN.value, is_pm=True)
        result = order.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.pm_margin_http_order, is_pm=True)
        self.assertEqual(parsed.order_side, "buy")
        self.assertEqual(parsed.commission, 0)  # HTTP margin订单可能没有即时手续费

    def test_pm_margin_ws_order(self):
        """测试PM账号MARGIN市场WS订单解析"""
        order = self._build_test_order(self.pm_margin_ws_order, MarketType.MARGIN.value, is_pm=True, is_http=False)
        result = order.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.pm_margin_ws_order, is_pm=True, is_http=False)
        self.assertEqual(parsed.commission, "0.00000160")
        self.assertEqual(parsed.order_type, "limit")

        # 经典账号测试

    def test_classic_spot_http_order(self):
        """测试经典账号SPOT市场HTTP订单解析"""
        order = self._build_test_order(self.spot_http_order, MarketType.SPOT.value)
        result = order.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.spot_http_order)
        self.assertEqual(parsed.order_side, "sell")
        self.assertEqual(parsed.order_type, "market")

    def test_classic_spot_ws_order(self):
        """测试经典账号SPOT市场WS订单解析"""
        order = self._build_test_order(self.spot_ws_order, MarketType.SPOT.value, is_http=False)
        result = order.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.spot_ws_order, is_http=False)
        self.assertEqual(parsed.order_side, "buy")
        self.assertEqual(parsed.commission, "0.00000150")

    def test_classic_ufutures_http_order(self):
        """测试经典账号UFUTURES市场HTTP订单解析"""
        order = self._build_test_order(self.ufutures_http_order, MarketType.UFUTURES.value)
        result = order.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.ufutures_http_order)
        self.assertEqual(parsed.operation, "open")  # BUY + LONG

    def test_classic_ufutures_ws_order(self):
        """测试经典账号UFUTURES市场WS订单解析"""
        order = self._build_test_order(self.ufutures_ws_order, MarketType.UFUTURES.value, is_http=False)
        result = order.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.ufutures_ws_order, is_http=False)
        self.assertEqual(parsed.commission, "0.00435148")

    def test_classic_margin_http_order(self):
        """测试经典账号MARGIN市场HTTP订单解析"""
        order = self._build_test_order(self.margin_http_order, MarketType.MARGIN.value)
        result = order.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.margin_http_order)
        self.assertEqual(parsed.order_side, "buy")
        self.assertEqual(float(parsed.total_average_price), 5.424015 / 0.0015)

    def test_classic_margin_ws_order(self):
        """测试经典账号MARGIN市场WS订单解析"""
        order = self._build_test_order(self.margin_ws_order, MarketType.MARGIN.value, is_http=False)
        result = order.parse()
        parsed = result[0]

        self._assert_common_fields(parsed, self.margin_ws_order, is_http=False)
        self.assertEqual(parsed.commission, "0.00000150")
        self.assertEqual(parsed.order_type, "limit")

    def test_all_order_states(self):
        """测试所有可能的订单状态转换"""
        order = Order("",{},{})
        test_cases = [
            ("NEW", "open"),
            ("PARTIALLY_FILLED", "open"),
            ("FILLED", "closed"),
            ("CANCELED", "canceled"),
            ("CANCELLED", "canceled"),
            ("PENDING_CANCEL", "canceling"),
            ("REJECTED", "rejected"),
            ("EXPIRED", "expired"),
            ("EXPIRED_IN_MATCH", "expired"),
            ("UNKNOWN", None)
        ]

        for input_state, expected in test_cases:
            with self.subTest(input_state=input_state):
                self.assertEqual(order.parse_order_state(input_state), expected)

    def test_all_order_types(self):
        """测试所有可能的订单类型转换"""
        order = Order("",{},{})
        test_cases = [
            ("LIMIT", "limit"),
            ("MARKET", "market"),
            ("STOP", "stop"),
            ("STOP_MARKET", "stop_market"),
            ("TAKE_PROFIT", "take_profit"),
            ("TAKE_PROFIT_MARKET", "take_profit_market"),
            ("TRAILING_STOP_MARKET", "trailing_stop_market"),
            ("LIMIT_MAKER", "limit"),
            ("UNKNOWN", "unknown")
        ]

        for input_type, expected in test_cases:
            with self.subTest(input_type=input_type):
                self.assertEqual(order.parse_order_type(input_type), expected)

    def test_all_operation_types(self):
        """测试所有可能的操作类型转换"""
        order = Order("",{},{})
        test_cases = [
            (("BUY", "LONG"), "open"),
            (("SELL", "LONG"), "close"),
            (("BUY", "SHORT"), "close"),
            (("SELL", "SHORT"), "open"),
            (("UNKNOWN", "UNKNOWN"), None)
        ]

        for (side, pos_side), expected in test_cases:
            with self.subTest(side=side, pos_side=pos_side):
                self.assertEqual(order.get_operation(side, pos_side), expected)


if __name__ == '__main__':
    unittest.main()
