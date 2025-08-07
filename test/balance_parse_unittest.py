import json
import unittest
from quantguard.exchange.binance.parser.balance import Balance
from quantguard.dao.balance import Balance as BaseBalance
from quantguard.common.enums import MarketType, ExchangeName, MessageTopic


class TestBalanceParse(unittest.TestCase):

    def setUp(self):
        self.pm_ufutures_http_balance = {'balance': {'tradeGroupId': '-1', 'assets': [{'asset': 'FDUSD', 'crossWalletBalance': '0.00000000', 'crossUnPnl': '0.00000000', 'maintMargin': '0.00000000', 'initialMargin': '0.00000000', 'positionInitialMargin': '0.00000000', 'openOrderInitialMargin': '0.00000000', 'updateTime': '0'}, {'asset': 'LDUSDT', 'crossWalletBalance': '0.00000000', 'crossUnPnl': '0.00000000', 'maintMargin': '0.00000000', 'initialMargin': '0.00000000', 'positionInitialMargin': '0.00000000', 'openOrderInitialMargin': '0.00000000', 'updateTime': '0'}, {'asset': 'BFUSD', 'crossWalletBalance': '0.00000000', 'crossUnPnl': '0.00000000', 'maintMargin': '0.00000000', 'initialMargin': '0.00000000', 'positionInitialMargin': '0.00000000', 'openOrderInitialMargin': '0.00000000', 'updateTime': '0'}, {'asset': 'BNB', 'crossWalletBalance': '0.00000000', 'crossUnPnl': '0.00000000', 'maintMargin': '0.00000000', 'initialMargin': '0.00000000', 'positionInitialMargin': '0.00000000', 'openOrderInitialMargin': '0.00000000', 'updateTime': '0'}, {'asset': 'ETH', 'crossWalletBalance': '0.00000000', 'crossUnPnl': '0.00000000', 'maintMargin': '0.00000000', 'initialMargin': '0.00000000', 'positionInitialMargin': '0.00000000', 'openOrderInitialMargin': '0.00000000', 'updateTime': '0'}, {'asset': 'BTC', 'crossWalletBalance': '0.00000000', 'crossUnPnl': '0.00000000', 'maintMargin': '0.00000000', 'initialMargin': '0.00000000', 'positionInitialMargin': '0.00000000', 'openOrderInitialMargin': '0.00000000', 'updateTime': '0'}, {'asset': 'USDT', 'crossWalletBalance': '-0.01986611', 'crossUnPnl': '0.13095000', 'maintMargin': '0.39784608', 'initialMargin': '0.79569216', 'positionInitialMargin': '0.79569216', 'openOrderInitialMargin': '0.00000000', 'updateTime': '1753408935028'}, {'asset': 'USDC', 'crossWalletBalance': '0.00000000', 'crossUnPnl': '0.00000000', 'maintMargin': '0.00000000', 'initialMargin': '0.00000000', 'positionInitialMargin': '0.00000000', 'openOrderInitialMargin': '0.00000000', 'updateTime': '0'}], 'positions': []}, 'price': {'ETH/USDT:USDT': {'symbol': 'ETHUSDT', 'priceChange': '46.40', 'priceChangePercent': '1.276', 'weightedAvgPrice': '3656.68', 'lastPrice': '3683.44', 'lastQty': '0.007', 'openPrice': '3637.04', 'highPrice': '3772.63', 'lowPrice': '3505.00', 'volume': '8091424.408', 'quoteVolume': '29587720190.63', 'openTime': '1753323060000', 'closeTime': '1753409510535', 'firstId': '6036239396', 'lastId': '6044690847', 'count': '8450458'}, 'ETC/USDT:USDT': {'symbol': 'ETCUSDT', 'priceChange': '-0.846', 'priceChangePercent': '-3.665', 'weightedAvgPrice': '22.441', 'lastPrice': '22.240', 'lastQty': '1.35', 'openPrice': '23.086', 'highPrice': '23.199', 'lowPrice': '21.253', 'volume': '9815743.14', 'quoteVolume': '220279774.519', 'openTime': '1753323060000', 'closeTime': '1753409508106', 'firstId': '1090874754', 'lastId': '1091722957', 'count': '848186'}, 'LTC/USDT:USDT': {'symbol': 'LTCUSDT', 'priceChange': '-2.42', 'priceChangePercent': '-2.126', 'weightedAvgPrice': '111.80', 'lastPrice': '111.40', 'lastQty': '1.433', 'openPrice': '113.82', 'highPrice': '115.41', 'lowPrice': '106.52', 'volume': '4861467.510', 'quoteVolume': '543506751.29', 'openTime': '1753323060000', 'closeTime': '1753409508574', 'firstId': '1194661999', 'lastId': '1195655400', 'count': '993362'}, 'BCH/USDT:USDT': {'symbol': 'BCHUSDT', 'priceChange': '2.96', 'priceChangePercent': '0.567', 'weightedAvgPrice': '515.83', 'lastPrice': '524.57', 'lastQty': '0.440', 'openPrice': '521.61', 'highPrice': '528.53', 'lowPrice': '490.00', 'volume': '946600.980', 'quoteVolume': '488289037.03', 'openTime': '1753323060000', 'closeTime': '1753409508183', 'firstId': '1051880032', 'lastId': '1052985544', 'count': '1105467'}, 'BTC/USDT:USDT': {'symbol': 'BTCUSDT', 'priceChange': '-1757.50', 'priceChangePercent': '-1.478', 'weightedAvgPrice': '118300.93', 'lastPrice': '117142.50', 'lastQty': '0.002', 'openPrice': '118900.00', 'highPrice': '119469.90', 'lowPrice': '117050.20', 'volume': '151527.227', 'quoteVolume': '17925811384.74', 'openTime': '1753323060000', 'closeTime': '1753409510564', 'firstId': '6497793730', 'lastId': '6500566362', 'count': '2772216'}, 'DEXE/USDT:USDT': {'symbol': 'DEXEUSDT', 'priceChange': '0.107000', 'priceChangePercent': '1.487', 'weightedAvgPrice': '7.191271', 'lastPrice': '7.305000', 'lastQty': '0.77', 'openPrice': '7.198000', 'highPrice': '7.343000', 'lowPrice': '7.047000', 'volume': '719013.59', 'quoteVolume': '5170621.702340', 'openTime': '1753323060000', 'closeTime': '1753409503248', 'firstId': '65270025', 'lastId': '65330267', 'count': '60242'}}}

        self.pm_spot_http_balance = {'balance': {'makerCommission': '10', 'takerCommission': '10', 'buyerCommission': '0', 'sellerCommission': '0', 'commissionRates': {'maker': '0.00100000', 'taker': '0.00100000', 'buyer': '0.00000000', 'seller': '0.00000000'}, 'canTrade': True, 'canWithdraw': True, 'canDeposit': True, 'brokered': False, 'requireSelfTradePrevention': False, 'preventSor': False, 'updateTime': '1753381325299', 'accountType': 'SPOT', 'balances': [{'asset': 'BTC', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'LTC', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'ETH', 'free': '0.00009840', 'locked': '0.00000000'}, {'asset': 'NEO', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'BNB', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'QTUM', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'EOS', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'SNT', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'BNT', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'GAS', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'BCC', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'USDT', 'free': '0.00000000', 'locked': '0.00000000'}], 'permissions': ['TRD_GRP_063'], 'uid': '28216579'}, 'price': {'BTC/USDT': {'symbol': 'BTCUSDT', 'priceChange': '-1790.60000000', 'priceChangePercent': '-1.505', 'weightedAvgPrice': '118268.98147261', 'prevClosePrice': '118956.61000000', 'lastPrice': '117166.02000000', 'lastQty': '0.01153000', 'bidPrice': '117166.01000000', 'bidQty': '1.62308000', 'askPrice': '117166.02000000', 'askQty': '2.71368000', 'openPrice': '118956.62000000', 'highPrice': '119450.00000000', 'lowPrice': '117103.10000000', 'volume': '18938.76963000', 'quoteVolume': '2239868994.48443930', 'openTime': '1753323045006', 'closeTime': '1753409445006', 'firstId': '5108234841', 'lastId': '5110445677', 'count': '2210837'}, 'ETH/USDT': {'symbol': 'ETHUSDT', 'priceChange': '49.88000000', 'priceChangePercent': '1.371', 'weightedAvgPrice': '3662.13838977', 'prevClosePrice': '3639.11000000', 'lastPrice': '3688.99000000', 'lastQty': '0.24960000', 'bidPrice': '3688.99000000', 'bidQty': '47.37470000', 'askPrice': '3689.00000000', 'askQty': '7.97810000', 'openPrice': '3639.11000000', 'highPrice': '3771.00000000', 'lowPrice': '3502.85000000', 'volume': '796248.70860000', 'quoteVolume': '2915972963.56853700', 'openTime': '1753323045014', 'closeTime': '1753409445014', 'firstId': '2650605181', 'lastId': '2654601622', 'count': '3996442'}, 'LTC/USDT': {'symbol': 'LTCUSDT', 'priceChange': '-2.12000000', 'priceChangePercent': '-1.862', 'weightedAvgPrice': '111.90393509', 'prevClosePrice': '113.84000000', 'lastPrice': '111.73000000', 'lastQty': '2.49700000', 'bidPrice': '111.72000000', 'bidQty': '0.73200000', 'askPrice': '111.73000000', 'askQty': '51.03800000', 'openPrice': '113.85000000', 'highPrice': '115.43000000', 'lowPrice': '106.58000000', 'volume': '770401.76900000', 'quoteVolume': '86210989.55434000', 'openTime': '1753323043945', 'closeTime': '1753409443945', 'firstId': '481609722', 'lastId': '482456927', 'count': '847206'}, 'ETC/USDT': {'symbol': 'ETCUSDT', 'priceChange': '-0.80000000', 'priceChangePercent': '-3.463', 'weightedAvgPrice': '22.40679981', 'prevClosePrice': '23.10000000', 'lastPrice': '22.30000000', 'lastQty': '6.65000000', 'bidPrice': '22.29000000', 'bidQty': '242.33000000', 'askPrice': '22.30000000', 'askQty': '246.06000000', 'openPrice': '23.10000000', 'highPrice': '23.20000000', 'lowPrice': '21.33000000', 'volume': '1049478.37000000', 'quoteVolume': '23515451.73850000', 'openTime': '1753323040332', 'closeTime': '1753409440332', 'firstId': '240235695', 'lastId': '240412688', 'count': '176994'}, 'BCH/USDT': {'symbol': 'BCHUSDT', 'priceChange': '2.90000000', 'priceChangePercent': '0.556', 'weightedAvgPrice': '515.74265757', 'prevClosePrice': '522.10000000', 'lastPrice': '524.90000000', 'lastQty': '4.83400000', 'bidPrice': '524.90000000', 'bidQty': '0.05300000', 'askPrice': '525.00000000', 'askQty': '13.01200000', 'openPrice': '522.00000000', 'highPrice': '528.50000000', 'lowPrice': '490.20000000', 'volume': '137668.88400000', 'quoteVolume': '71001716.09910000', 'openTime': '1753323044652', 'closeTime': '1753409444652', 'firstId': '236619054', 'lastId': '237089176', 'count': '470123'}, 'DEXE/USDT': {'symbol': 'DEXEUSDT', 'priceChange': '0.10300000', 'priceChangePercent': '1.429', 'weightedAvgPrice': '7.21161727', 'prevClosePrice': '7.20200000', 'lastPrice': '7.31000000', 'lastQty': '1.05000000', 'bidPrice': '7.31000000', 'bidQty': '2.81000000', 'askPrice': '7.31300000', 'askQty': '3.12000000', 'openPrice': '7.20700000', 'highPrice': '7.34500000', 'lowPrice': '7.05000000', 'volume': '106238.47000000', 'quoteVolume': '766151.18464000', 'openTime': '1753323016981', 'closeTime': '1753409416981', 'firstId': '52568193', 'lastId': '52580685', 'count': '12493'}}}

        self.pm_margin_http_balance = {'balance': [{'asset': 'ETH', 'totalWalletBalance': '0.0000984', 'crossMarginAsset': '0.0000984', 'crossMarginBorrowed': '0.0', 'crossMarginFree': '0.0000984', 'crossMarginInterest': '0.0', 'crossMarginLocked': '0.0', 'umWalletBalance': '0.0', 'umUnrealizedPNL': '0.0', 'cmWalletBalance': '0.0', 'cmUnrealizedPNL': '0.0', 'updateTime': '1753395707949', 'negativeBalance': '0.0'}, {'asset': 'USDT', 'totalWalletBalance': '7.48876259', 'crossMarginAsset': '7.5086287', 'crossMarginBorrowed': '0.0', 'crossMarginFree': '7.5086287', 'crossMarginInterest': '0.0', 'crossMarginLocked': '0.0', 'umWalletBalance': '-0.01986611', 'umUnrealizedPNL': '0.03645', 'cmWalletBalance': '0.0', 'cmUnrealizedPNL': '0.0', 'updateTime': '1753408935028', 'negativeBalance': '0.0'}], 'price': {'BTC/USDT': {'symbol': 'BTCUSDT', 'priceChange': '-1826.65000000', 'priceChangePercent': '-1.536', 'weightedAvgPrice': '118259.09027751', 'prevClosePrice': '118926.64000000', 'lastPrice': '117100.00000000', 'lastQty': '0.01723000', 'bidPrice': '117099.99000000', 'bidQty': '7.51547000', 'askPrice': '117100.00000000', 'askQty': '3.53312000', 'openPrice': '118926.65000000', 'highPrice': '119450.00000000', 'lowPrice': '117099.99000000', 'volume': '19095.50968000', 'quoteVolume': '2258217603.14223990', 'openTime': '1753323165010', 'closeTime': '1753409565010', 'firstId': '5108236832', 'lastId': '5110452000', 'count': '2215169'}, 'ETH/USDT': {'symbol': 'ETHUSDT', 'priceChange': '38.40000000', 'priceChangePercent': '1.054', 'weightedAvgPrice': '3662.15954688', 'prevClosePrice': '3643.13000000', 'lastPrice': '3681.53000000', 'lastQty': '0.01080000', 'bidPrice': '3681.52000000', 'bidQty': '43.12990000', 'askPrice': '3681.53000000', 'askQty': '17.42790000', 'openPrice': '3643.13000000', 'highPrice': '3771.00000000', 'lowPrice': '3502.85000000', 'volume': '796572.83410000', 'quoteVolume': '2917176809.18343000', 'openTime': '1753323165004', 'closeTime': '1753409565004', 'firstId': '2650608794', 'lastId': '2654606150', 'count': '3997357'}, 'LTC/USDT': {'symbol': 'LTCUSDT', 'priceChange': '-2.56000000', 'priceChangePercent': '-2.248', 'weightedAvgPrice': '111.90327016', 'prevClosePrice': '113.87000000', 'lastPrice': '111.31000000', 'lastQty': '0.15800000', 'bidPrice': '111.31000000', 'bidQty': '25.94000000', 'askPrice': '111.32000000', 'askQty': '25.15400000', 'openPrice': '113.87000000', 'highPrice': '115.43000000', 'lowPrice': '106.58000000', 'volume': '771020.71500000', 'quoteVolume': '86279739.36932000', 'openTime': '1753323165101', 'closeTime': '1753409565101', 'firstId': '481610036', 'lastId': '482457735', 'count': '847700'}, 'ETC/USDT': {'symbol': 'ETCUSDT', 'priceChange': '-0.87000000', 'priceChangePercent': '-3.768', 'weightedAvgPrice': '22.40633266', 'prevClosePrice': '23.10000000', 'lastPrice': '22.22000000', 'lastQty': '4.56000000', 'bidPrice': '22.22000000', 'bidQty': '117.45000000', 'askPrice': '22.23000000', 'askQty': '259.11000000', 'openPrice': '23.09000000', 'highPrice': '23.20000000', 'lowPrice': '21.33000000', 'volume': '1049620.09000000', 'quoteVolume': '23518136.90720000', 'openTime': '1753323164326', 'closeTime': '1753409564326', 'firstId': '240235821', 'lastId': '240412853', 'count': '177033'}, 'BCH/USDT': {'symbol': 'BCHUSDT', 'priceChange': '1.40000000', 'priceChangePercent': '0.268', 'weightedAvgPrice': '515.74323909', 'prevClosePrice': '522.80000000', 'lastPrice': '524.30000000', 'lastQty': '0.09500000', 'bidPrice': '524.20000000', 'bidQty': '1.78000000', 'askPrice': '524.30000000', 'askQty': '4.77500000', 'openPrice': '522.90000000', 'highPrice': '528.50000000', 'lowPrice': '490.20000000', 'volume': '137670.39400000', 'quoteVolume': '71002574.92800000', 'openTime': '1753323164665', 'closeTime': '1753409564665', 'firstId': '236619261', 'lastId': '237089483', 'count': '470223'}, 'DEXE/USDT': {'symbol': 'DEXEUSDT', 'priceChange': '0.09600000', 'priceChangePercent': '1.331', 'weightedAvgPrice': '7.21166068', 'prevClosePrice': '7.20200000', 'lastPrice': '7.30700000', 'lastQty': '13.19000000', 'bidPrice': '7.30400000', 'bidQty': '1.94000000', 'askPrice': '7.30800000', 'askQty': '6.11000000', 'openPrice': '7.21100000', 'highPrice': '7.34500000', 'lowPrice': '7.05000000', 'volume': '106284.24000000', 'quoteVolume': '766485.87434000', 'openTime': '1753323163421', 'closeTime': '1753409563421', 'firstId': '52568196', 'lastId': '52580699', 'count': '12504'}}}

        self.ufutures_http_balance = {'balance': {'totalInitialMargin': '2.95642901', 'totalMaintMargin': '1.18257160', 'totalWalletBalance': '9.50240343', 'totalUnrealizedProfit': '1.87892605', 'totalMarginBalance': '11.38132948', 'totalPositionInitialMargin': '2.95642901', 'totalOpenOrderInitialMargin': '0.00000000', 'totalCrossWalletBalance': '9.50240343', 'totalCrossUnPnl': '1.87892605', 'availableBalance': '8.42490047', 'maxWithdrawAmount': '8.31983183', 'assets': [{'asset': 'FDUSD', 'walletBalance': '0.00000000', 'unrealizedProfit': '0.00000000', 'marginBalance': '0.00000000', 'maintMargin': '0.00000000', 'initialMargin': '0.00000000', 'positionInitialMargin': '0.00000000', 'openOrderInitialMargin': '0.00000000', 'crossWalletBalance': '0.00000000', 'crossUnPnl': '0.00000000', 'availableBalance': '0.00000000', 'maxWithdrawAmount': '0.00000000', 'updateTime': '0'}, {'asset': 'LDUSDT', 'walletBalance': '0.00000000', 'unrealizedProfit': '0.00000000', 'marginBalance': '0.00000000', 'maintMargin': '0.00000000', 'initialMargin': '0.00000000', 'positionInitialMargin': '0.00000000', 'openOrderInitialMargin': '0.00000000', 'crossWalletBalance': '0.00000000', 'crossUnPnl': '0.00000000', 'availableBalance': '0.00000000', 'maxWithdrawAmount': '0.00000000', 'updateTime': '0'}, {'asset': 'BFUSD', 'walletBalance': '0.00000000', 'unrealizedProfit': '0.00000000', 'marginBalance': '0.00000000', 'maintMargin': '0.00000000', 'initialMargin': '0.00000000', 'positionInitialMargin': '0.00000000', 'openOrderInitialMargin': '0.00000000', 'crossWalletBalance': '0.00000000', 'crossUnPnl': '0.00000000', 'availableBalance': '0.00000000', 'maxWithdrawAmount': '0.00000000', 'updateTime': '0'}, {'asset': 'BNB', 'walletBalance': '0.00000000', 'unrealizedProfit': '0.00000000', 'marginBalance': '0.00000000', 'maintMargin': '0.00000000', 'initialMargin': '0.00000000', 'positionInitialMargin': '0.00000000', 'openOrderInitialMargin': '0.00000000', 'crossWalletBalance': '0.00000000', 'crossUnPnl': '0.00000000', 'availableBalance': '0.00000000', 'maxWithdrawAmount': '0.00000000', 'updateTime': '0'}, {'asset': 'ETH', 'walletBalance': '0.00019680', 'unrealizedProfit': '0.00000000', 'marginBalance': '0.00019680', 'maintMargin': '0.00000000', 'initialMargin': '0.00000000', 'positionInitialMargin': '0.00000000', 'openOrderInitialMargin': '0.00000000', 'crossWalletBalance': '0.00019680', 'crossUnPnl': '0.00000000', 'availableBalance': '0.00019680', 'maxWithdrawAmount': '0.00019680', 'updateTime': '1753410469970'}, {'asset': 'BTC', 'walletBalance': '0.00000000', 'unrealizedProfit': '0.00000000', 'marginBalance': '0.00000000', 'maintMargin': '0.00000000', 'initialMargin': '0.00000000', 'positionInitialMargin': '0.00000000', 'openOrderInitialMargin': '0.00000000', 'crossWalletBalance': '0.00000000', 'crossUnPnl': '0.00000000', 'availableBalance': '0.00000000', 'maxWithdrawAmount': '0.00000000', 'updateTime': '0'}, {'asset': 'USDT', 'walletBalance': '9.50240343', 'unrealizedProfit': '1.87892605', 'marginBalance': '11.38132948', 'maintMargin': '1.18257160', 'initialMargin': '2.95642901', 'positionInitialMargin': '2.95642901', 'openOrderInitialMargin': '0.00000000', 'crossWalletBalance': '9.50240343', 'crossUnPnl': '1.87892605', 'availableBalance': '8.42490047', 'maxWithdrawAmount': '8.31983183', 'updateTime': '1753438621888'}, {'asset': 'USDC', 'walletBalance': '0.00000000', 'unrealizedProfit': '0.00000000', 'marginBalance': '0.00000000', 'maintMargin': '0.00000000', 'initialMargin': '0.00000000', 'positionInitialMargin': '0.00000000', 'openOrderInitialMargin': '0.00000000', 'crossWalletBalance': '0.00000000', 'crossUnPnl': '0.00000000', 'availableBalance': '0.00000000', 'maxWithdrawAmount': '0.00000000', 'updateTime': '0'}], 'positions': [{'symbol': 'ETHUSDT', 'positionSide': 'LONG', 'positionAmt': '0.017', 'unrealizedProfit': '1.47739272', 'isolatedMargin': '0', 'notional': '63.14990000', 'isolatedWallet': '0', 'initialMargin': '0.63149900', 'maintMargin': '0.25259960', 'updateTime': '1753438587949'}, {'symbol': 'BTCUSDT', 'positionSide': 'LONG', 'positionAmt': '0.002', 'unrealizedProfit': '0.40153333', 'isolatedMargin': '0', 'notional': '232.49300000', 'isolatedWallet': '0', 'initialMargin': '2.32493001', 'maintMargin': '0.92997200', 'updateTime': '1753438621888'}]}, 'price': {'LTC/USDT:USDT': {'symbol': 'LTCUSDT', 'priceChange': '2.22', 'priceChangePercent': '1.965', 'weightedAvgPrice': '112.17', 'lastPrice': '115.19', 'lastQty': '0.349', 'openPrice': '112.97', 'highPrice': '115.41', 'lowPrice': '108.15', 'volume': '4346819.803', 'quoteVolume': '487566069.39', 'openTime': '1753352460000', 'closeTime': '1753438916099', 'firstId': '1195085354', 'lastId': '1196037055', 'count': '951673'}, 'BCH/USDT:USDT': {'symbol': 'BCHUSDT', 'priceChange': '30.88', 'priceChangePercent': '5.893', 'weightedAvgPrice': '524.66', 'lastPrice': '554.93', 'lastQty': '0.132', 'openPrice': '524.05', 'highPrice': '557.29', 'lowPrice': '509.21', 'volume': '909569.501', 'quoteVolume': '477211756.45', 'openTime': '1753352460000', 'closeTime': '1753438915769', 'firstId': '1052306217', 'lastId': '1053473369', 'count': '1167095'}, 'ETC/USDT:USDT': {'symbol': 'ETCUSDT', 'priceChange': '-0.191', 'priceChangePercent': '-0.843', 'weightedAvgPrice': '22.352', 'lastPrice': '22.479', 'lastQty': '4.00', 'openPrice': '22.670', 'highPrice': '23.199', 'lowPrice': '21.502', 'volume': '8443299.52', 'quoteVolume': '188727886.623', 'openTime': '1753352460000', 'closeTime': '1753438916166', 'firstId': '1091227294', 'lastId': '1091993359', 'count': '766052'}, 'DEXE/USDT:USDT': {'symbol': 'DEXEUSDT', 'priceChange': '0.128000', 'priceChangePercent': '1.776', 'weightedAvgPrice': '7.254502', 'lastPrice': '7.334000', 'lastQty': '2.25', 'openPrice': '7.206000', 'highPrice': '7.346000', 'lowPrice': '7.154000', 'volume': '561157.38', 'quoteVolume': '4070917.351930', 'openTime': '1753352460000', 'closeTime': '1753438906906', 'firstId': '65295793', 'lastId': '65351416', 'count': '55622'}, 'ETH/USDT:USDT': {'symbol': 'ETHUSDT', 'priceChange': '90.77', 'priceChangePercent': '2.505', 'weightedAvgPrice': '3671.22', 'lastPrice': '3714.38', 'lastQty': '0.007', 'openPrice': '3623.61', 'highPrice': '3772.63', 'lowPrice': '3570.13', 'volume': '8823258.261', 'quoteVolume': '32392130137.83', 'openTime': '1753352460000', 'closeTime': '1753438915601', 'firstId': '6039045686', 'lastId': '6048456664', 'count': '9410086'}, 'BTC/USDT:USDT': {'symbol': 'BTCUSDT', 'priceChange': '-1938.10', 'priceChangePercent': '-1.640', 'weightedAvgPrice': '116796.60', 'lastPrice': '116226.00', 'lastQty': '0.113', 'openPrice': '118164.10', 'highPrice': '119469.90', 'lowPrice': '114667.30', 'volume': '231228.805', 'quoteVolume': '27006739024.62', 'openTime': '1753352460000', 'closeTime': '1753438915606', 'firstId': '6498771396', 'lastId': '6502704537', 'count': '3932458'}}}
        self.spot_http_balance = {'balance': {'makerCommission': '10', 'takerCommission': '10', 'buyerCommission': '0', 'sellerCommission': '0', 'commissionRates': {'maker': '0.00100000', 'taker': '0.00100000', 'buyer': '0.00000000', 'seller': '0.00000000'}, 'canTrade': True, 'canWithdraw': True, 'canDeposit': True, 'brokered': False, 'requireSelfTradePrevention': False, 'preventSor': False, 'updateTime': '1753423576876', 'accountType': 'SPOT', 'balances': [{'asset': 'BTC', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'LTC', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'ETH', 'free': '0.00009850', 'locked': '0.00000000'}, {'asset': 'NEO', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'BNB', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'QTUM', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'EOS', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'SNT', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'BNT', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'GAS', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'BCC', 'free': '0.00000000', 'locked': '0.00000000'}, {'asset': 'USDT', 'free': '0.00000000', 'locked': '0.00000000'},{'asset': 'LDUSDT', 'free': '15.86615209', 'locked': '0.00000000'}], 'permissions': ['TRD_GRP_063'], 'uid': '28216579'}, 'price': {'BTC/USDT': {'symbol': 'BTCUSDT', 'priceChange': '-1897.76000000', 'priceChangePercent': '-1.606', 'weightedAvgPrice': '116669.91211922', 'prevClosePrice': '118166.32000000', 'lastPrice': '116268.56000000', 'lastQty': '0.00722000', 'bidPrice': '116268.55000000', 'bidQty': '10.42943000', 'askPrice': '116268.56000000', 'askQty': '0.98209000', 'openPrice': '118166.32000000', 'highPrice': '119450.00000000', 'lowPrice': '114723.16000000', 'volume': '34203.68801000', 'quoteVolume': '3990541274.27979610', 'openTime': '1753352519012', 'closeTime': '1753438919012', 'firstId': '5108989179', 'lastId': '5112085710', 'count': '3096532'}, 'ETH/USDT': {'symbol': 'ETHUSDT', 'priceChange': '94.02000000', 'priceChangePercent': '2.596', 'weightedAvgPrice': '3674.99242046', 'prevClosePrice': '3621.11000000', 'lastPrice': '3715.12000000', 'lastQty': '0.02060000', 'bidPrice': '3715.11000000', 'bidQty': '13.61540000', 'askPrice': '3715.12000000', 'askQty': '22.12120000', 'openPrice': '3621.10000000', 'highPrice': '3771.00000000', 'lowPrice': '3573.76000000', 'volume': '890266.50400000', 'quoteVolume': '3271722654.39270900', 'openTime': '1753352519004', 'closeTime': '1753438919004', 'firstId': '2651967362', 'lastId': '2656490136', 'count': '4522775'}, 'LTC/USDT': {'symbol': 'LTCUSDT', 'priceChange': '2.34000000', 'priceChangePercent': '2.073', 'weightedAvgPrice': '112.23495111', 'prevClosePrice': '112.87000000', 'lastPrice': '115.20000000', 'lastQty': '8.85300000', 'bidPrice': '115.19000000', 'bidQty': '45.13500000', 'askPrice': '115.20000000', 'askQty': '33.35900000', 'openPrice': '112.86000000', 'highPrice': '115.43000000', 'lowPrice': '108.18000000', 'volume': '707363.04500000', 'quoteVolume': '79390856.76964000', 'openTime': '1753352519192', 'closeTime': '1753438919192', 'firstId': '481975904', 'lastId': '482750887', 'count': '774984'}, 'ETC/USDT': {'symbol': 'ETCUSDT', 'priceChange': '-0.16000000', 'priceChangePercent': '-0.706', 'weightedAvgPrice': '22.37161836', 'prevClosePrice': '22.65000000', 'lastPrice': '22.49000000', 'lastQty': '26.45000000', 'bidPrice': '22.48000000', 'bidQty': '424.94000000', 'askPrice': '22.49000000', 'askQty': '153.24000000', 'openPrice': '22.65000000', 'highPrice': '23.20000000', 'lowPrice': '21.52000000', 'volume': '832934.13000000', 'quoteVolume': '18634084.47590000', 'openTime': '1753352519164', 'closeTime': '1753438919164', 'firstId': '240314314', 'lastId': '240467776', 'count': '153463'}, 'BCH/USDT': {'symbol': 'BCHUSDT', 'priceChange': '30.50000000', 'priceChangePercent': '5.818', 'weightedAvgPrice': '526.53911391', 'prevClosePrice': '524.30000000', 'lastPrice': '554.70000000', 'lastQty': '12.68700000', 'bidPrice': '554.70000000', 'bidQty': '13.68300000', 'askPrice': '554.80000000', 'askQty': '1.60700000', 'openPrice': '524.20000000', 'highPrice': '556.50000000', 'lowPrice': '509.30000000', 'volume': '154618.26800000', 'quoteVolume': '81412565.82670000', 'openTime': '1753352519635', 'closeTime': '1753438919635', 'firstId': '236800493', 'lastId': '237288422', 'count': '487930'}, 'DEXE/USDT': {'symbol': 'DEXEUSDT', 'priceChange': '0.13000000', 'priceChangePercent': '1.804', 'weightedAvgPrice': '7.25979689', 'prevClosePrice': '7.20600000', 'lastPrice': '7.33700000', 'lastQty': '38.29000000', 'bidPrice': '7.33500000', 'bidQty': '19.29000000', 'askPrice': '7.33800000', 'askQty': '55.19000000', 'openPrice': '7.20700000', 'highPrice': '7.34700000', 'lowPrice': '7.16500000', 'volume': '85491.30000000', 'quoteVolume': '620649.47359000', 'openTime': '1753352515437', 'closeTime': '1753438915437', 'firstId': '52573998', 'lastId': '52585314', 'count': '11317'}}}
        self.margin_http_balance = {'data': {'balance': {'tradeEnabled': True, 'transferEnabled': True, 'transferInEnabled': True, 'transferOutEnabled': True, 'borrowEnabled': True, 'marginLevel': '999', 'totalAssetOfBtc': '0.00004966', 'totalLiabilityOfBtc': '0', 'totalNetAssetOfBtc': '0.00004966', 'userAssets': [{'asset': 'USDT', 'free': '0.20477995', 'locked': '0', 'borrowed': '0', 'interest': '0', 'netAsset': '0.20477995'}, {'asset': 'OXT', 'free': '0', 'locked': '0', 'borrowed': '0', 'interest': '0', 'netAsset': '0'}, {'asset': 'DASH', 'free': '0', 'locked': '0', 'borrowed': '0', 'interest': '0', 'netAsset': '0'}, {'asset': 'USDP', 'free': '0', 'locked': '0', 'borrowed': '0', 'interest': '0', 'netAsset': '0'}, {'asset': 'SAGA', 'free': '0', 'locked': '0', 'borrowed': '0', 'interest': '0', 'netAsset': '0'}], 'collateralMarginLevel': '999', 'totalCollateralValueInUSDT': '5.77204374', 'accountType': 'MARGIN_1', 'created': True}, 'price': {'BTC/USDT': {'symbol': 'BTCUSDT', 'priceChange': '-1880.75000000', 'priceChangePercent': '-1.592', 'weightedAvgPrice': '116669.89509216', 'prevClosePrice': '118149.30000000', 'lastPrice': '116268.55000000', 'lastQty': '0.00014000', 'bidPrice': '116268.55000000', 'bidQty': '9.19099000', 'askPrice': '116268.56000000', 'askQty': '0.34620000', 'openPrice': '118149.30000000', 'highPrice': '119450.00000000', 'lowPrice': '114723.16000000', 'volume': '34203.52209000', 'quoteVolume': '3990521334.02260110', 'openTime': '1753352523002', 'closeTime': '1753438923002', 'firstId': '5108989725', 'lastId': '5112085738', 'count': '3096014'}, 'ETH/USDT': {'symbol': 'ETHUSDT', 'priceChange': '96.64000000', 'priceChangePercent': '2.670', 'weightedAvgPrice': '3675.00601592', 'prevClosePrice': '3618.86000000', 'lastPrice': '3715.49000000', 'lastQty': '53.26710000', 'bidPrice': '3715.49000000', 'bidQty': '0.43930000', 'askPrice': '3715.50000000', 'askQty': '30.80650000', 'openPrice': '3618.85000000', 'highPrice': '3771.00000000', 'lowPrice': '3573.76000000', 'volume': '890147.53960000', 'quoteVolume': '3271297563.08786000', 'openTime': '1753352523009', 'closeTime': '1753438923009', 'firstId': '2651968301', 'lastId': '2656490226', 'count': '4521926'}, 'LTC/USDT': {'symbol': 'LTCUSDT', 'priceChange': '2.42000000', 'priceChangePercent': '2.146', 'weightedAvgPrice': '112.23521103', 'prevClosePrice': '112.79000000', 'lastPrice': '115.20000000', 'lastQty': '0.72400000', 'bidPrice': '115.20000000', 'bidQty': '100.04500000', 'askPrice': '115.21000000', 'askQty': '67.77300000', 'openPrice': '112.78000000', 'highPrice': '115.43000000', 'lowPrice': '108.18000000', 'volume': '707367.70900000', 'quoteVolume': '79391564.09395000', 'openTime': '1753352523173', 'closeTime': '1753438923173', 'firstId': '481976059', 'lastId': '482750920', 'count': '774862'}, 'ETC/USDT': {'symbol': 'ETCUSDT', 'priceChange': '-0.12000000', 'priceChangePercent': '-0.531', 'weightedAvgPrice': '22.37158561', 'prevClosePrice': '22.63000000', 'lastPrice': '22.50000000', 'lastQty': '8.00000000', 'bidPrice': '22.49000000', 'bidQty': '715.94000000', 'askPrice': '22.50000000', 'askQty': '376.06000000', 'openPrice': '22.62000000', 'highPrice': '23.20000000', 'lowPrice': '21.52000000', 'volume': '832867.85000000', 'quoteVolume': '18632574.41150000', 'openTime': '1753352523339', 'closeTime': '1753438923339', 'firstId': '240314355', 'lastId': '240467789', 'count': '153435'}, 'BCH/USDT': {'symbol': 'BCHUSDT', 'priceChange': '31.10000000', 'priceChangePercent': '5.939', 'weightedAvgPrice': '526.54209965', 'prevClosePrice': '523.80000000', 'lastPrice': '554.80000000', 'lastQty': '3.72400000', 'bidPrice': '554.70000000', 'bidQty': '7.18700000', 'askPrice': '554.80000000', 'askQty': '7.27500000', 'openPrice': '523.70000000', 'highPrice': '556.50000000', 'lowPrice': '509.30000000', 'volume': '154622.14100000', 'quoteVolume': '81415066.77470000', 'openTime': '1753352523522', 'closeTime': '1753438923522', 'firstId': '236800562', 'lastId': '237288497', 'count': '487936'}, 'DEXE/USDT': {'symbol': 'DEXEUSDT', 'priceChange': '0.13000000', 'priceChangePercent': '1.804', 'weightedAvgPrice': '7.25979689', 'prevClosePrice': '7.20600000', 'lastPrice': '7.33700000', 'lastQty': '38.29000000', 'bidPrice': '7.33500000', 'bidQty': '19.29000000', 'askPrice': '7.33800000', 'askQty': '55.19000000', 'openPrice': '7.20700000', 'highPrice': '7.34700000', 'lowPrice': '7.16500000', 'volume': '85491.30000000', 'quoteVolume': '620649.47359000', 'openTime': '1753352515437', 'closeTime': '1753438915437', 'firstId': '52573998', 'lastId': '52585314', 'count': '11317'}}}}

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

    def _build_test_balance(self, balance_data, price_data, market_type, is_pm=False):
        """构建测试余额对象"""
        meta = self.pm_meta.copy() if is_pm else self.classic_meta.copy()
        meta["market_type"] = market_type

        return Balance.build_message(
            clazz=Balance,
            info={"balance": balance_data, "price": price_data},
            topic=MessageTopic.BINANCE_BALANCE_TOPIC,
            account_name=meta["acc"],
            is_profile_margin=is_pm,
            type=market_type
        )

    def _assert_common_fields(self, parsed, source_balance, is_pm=False, market_type=None):
        """验证余额通用字段"""
        # 基础信息字段
        expected_name = self.pm_meta["acc"] if is_pm else self.classic_meta["acc"]
        self.assertEqual(parsed.name, expected_name)
        self.assertEqual(parsed.exchange, ExchangeName.BINANCE.value)
        self.assertEqual(parsed.market_type, market_type)

        # 资产信息验证
        self.assertIsNotNone(parsed.asset)
        self.assertTrue(isinstance(parsed.total, float))
        self.assertTrue(isinstance(parsed.available, float))
        self.assertTrue(parsed.frozen >= 0)

        # 时间字段验证
        if market_type == MarketType.UFUTURES.value:
            if is_pm:
                self.assertEqual(parsed.ts, int(source_balance["updateTime"]))
            else:
                self.assertEqual(parsed.ts, int(source_balance["updateTime"]))
        elif market_type == MarketType.SPOT.value:
            self.assertEqual(parsed.ts, int(source_balance["updateTime"]))
        elif market_type == MarketType.MARGIN.value:
            if is_pm:
                self.assertEqual(parsed.ts, int(source_balance["updateTime"]))
            else:
                self.assertIsInstance(parsed.ts, int)

    def test_pm_ufutures_http_balance(self):
        """测试PM账号UFUTURES市场HTTP余额解析"""
        balance_data = self.pm_ufutures_http_balance["balance"]
        price_data = self.pm_ufutures_http_balance["price"]

        balance = self._build_test_balance(
            balance_data, price_data,
            MarketType.UFUTURES.value, is_pm=True
        )
        result = balance.parse()

        # 检查非零余额记录
        usdt_balance = [b for b in result if b.asset == "USDT"][0]
        self._assert_common_fields(usdt_balance, balance_data["assets"][6],
                                   is_pm=True, market_type=MarketType.UFUTURES.value)

        self.assertEqual(float(usdt_balance.total), -0.01986611)
        self.assertEqual(float(usdt_balance.unrealized_pnl), 0.13095000)

    def test_pm_spot_http_balance(self):
        """测试PM账号SPOT市场HTTP余额解析"""
        balance_data = self.pm_spot_http_balance["balance"]
        price_data = self.pm_spot_http_balance["price"]

        balance = self._build_test_balance(
            balance_data, price_data,
            MarketType.SPOT.value, is_pm=True
        )
        result = balance.parse()

        # ETH有余额
        eth_balance = [b for b in result if b.asset == "ETH"][0]
        self._assert_common_fields(eth_balance, balance_data,
                                   is_pm=True, market_type=MarketType.SPOT.value)

        self.assertEqual(float(eth_balance.total), 0.00009840)
        self.assertEqual(float(eth_balance.available), 0.00009840)

    def test_pm_margin_http_balance(self):
        """测试PM账号MARGIN市场HTTP余额解析"""
        balance_data = self.pm_margin_http_balance["balance"][0]  # ETH余额
        price_data = self.pm_margin_http_balance["price"]

        balance = self._build_test_balance(
            self.pm_margin_http_balance["balance"], price_data,
            MarketType.MARGIN.value, is_pm=True
        )
        result = balance.parse()

        eth_balance = [b for b in result if b.asset == "ETH"][0]
        self._assert_common_fields(eth_balance, balance_data,
                                   is_pm=True, market_type=MarketType.MARGIN.value)

        self.assertEqual(float(eth_balance.total), 0.0000984)
        self.assertEqual(float(eth_balance.borrowed), 0.0)

    def test_classic_ufutures_http_balance(self):
        """测试经典账号UFUTURES市场HTTP余额解析"""
        balance_data = self.ufutures_http_balance["balance"]
        price_data = self.ufutures_http_balance["price"]

        balance = self._build_test_balance(
            balance_data, price_data,
            MarketType.UFUTURES.value
        )
        result = balance.parse()

        # USDT有余额
        usdt_balance = [b for b in result if b.asset == "USDT"][0]
        self._assert_common_fields(usdt_balance, balance_data["assets"][6],
                                   market_type=MarketType.UFUTURES.value)

        self.assertEqual(float(usdt_balance.total), 9.50240343)
        self.assertEqual(float(usdt_balance.unrealized_pnl), 1.87892605)

    def test_classic_spot_http_balance(self):
        """测试经典账号SPOT市场HTTP余额解析"""
        balance_data = self.spot_http_balance["balance"]
        price_data = self.spot_http_balance["price"]

        balance = self._build_test_balance(
            balance_data, price_data,
            MarketType.SPOT.value
        )
        result = balance.parse()

        # LDUSDT有余额
        ldusdt_balance = [b for b in result if b.asset == "LDUSDT"][0]
        self._assert_common_fields(ldusdt_balance, balance_data,
                                   market_type=MarketType.SPOT.value)

        self.assertEqual(float(ldusdt_balance.total), 15.86615209)
        self.assertEqual(float(ldusdt_balance.available), 15.86615209)

    def test_classic_margin_http_balance(self):
        """测试经典账号MARGIN市场HTTP余额解析"""
        balance_data = self.margin_http_balance["data"]["balance"]
        price_data = self.margin_http_balance["data"]["price"]

        balance = self._build_test_balance(
            balance_data, price_data,
            MarketType.MARGIN.value
        )
        result = balance.parse()

        # USDT有余额
        usdt_balance = [b for b in result if b.asset == "USDT"][0]
        self._assert_common_fields(usdt_balance, balance_data,
                                   market_type=MarketType.MARGIN.value)

        self.assertEqual(float(usdt_balance.total), 0.20477995)
        self.assertEqual(float(usdt_balance.borrowed), 0.0)

    def test_zero_balance_filtering(self):
        """测试零余额过滤"""
        balance_data = self.pm_spot_http_balance["balance"]
        price_data = self.pm_spot_http_balance["price"]

        balance = self._build_test_balance(
            balance_data, price_data,
            MarketType.SPOT.value, is_pm=True
        )
        result = balance.parse()

        # 检查零余额资产是否被过滤
        zero_balance_assets = ["BTC", "LTC", "BNB", "USDT"]
        for asset in zero_balance_assets:
            self.assertEqual(len([b for b in result if b.asset == asset]), 0)