class BaseError(Exception):
    pass


'''
    提交的交易类型不支持详见 :class :common.enum.MarketType
'''


class MarketNotSupported(BaseError):
    pass
