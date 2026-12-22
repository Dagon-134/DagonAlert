from dataclasses import dataclass


@dataclass
class Coin:
    symbol: str
    quote_asset: str
    status: str
    contract_type: str

    @classmethod
    def from_binance(cls, symbol):
        return cls(
            symbol=symbol.symbol,
            quote_asset=symbol.quote_asset,
            status=symbol.status,
            contract_type=symbol.contract_type,
        )
