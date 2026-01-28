import MetaTrader5 as mt5
import logging

logger = logging.getLogger("executor")

class MT5Executor:
    def __init__(self, login, password, server):
        self.login = login
        self.password = password
        self.server = server

    def connect(self):
        if not mt5.initialize():
            logger.error("initialize() failed")
            return False
        
        authorized = mt5.login(self.login, password=self.password, server=self.server)
        if authorized:
            logger.info("Connected to MT5 account")
        else:
            logger.error(f"Failed to connect: {mt5.last_error()}")
        return authorized

    def place_order(self, signal):
        """
        signal: dict containing entry, sl, tp, direction, symbol, lots
        """
        symbol = signal["symbol"]
        
        # Check if symbol is available
        symbol_info = mt5.symbol_info(symbol)
        if not symbol_info:
            logger.error(f"{symbol} not found")
            return False

        if not symbol_info.visible:
            if not mt5.symbol_select(symbol, True):
                return False

        # Prepare Order Request
        # Determine Order Type (LIMIT or STOP)
        # This implementation assumes generic pending logic, logic can be refined
        
        current_price = mt5.symbol_info_tick(symbol).ask
        action = mt5.ORDER_TYPE_BUY_LIMIT # Default placeholder
        
        # Logic to determine Limit vs Stop based on current price vs entry
        if signal["direction"] == "LONG":
            if signal["entry_price"] < current_price:
                action = mt5.ORDER_TYPE_BUY_LIMIT
            else:
                action = mt5.ORDER_TYPE_BUY_STOP
        else: # SHORT
            if signal["entry_price"] > current_price:
                action = mt5.ORDER_TYPE_SELL_LIMIT
            else:
                action = mt5.ORDER_TYPE_SELL_STOP

        request = {
            "action": mt5.TRADE_ACTION_PENDING,
            "symbol": symbol,
            "volume": float(signal.get("lot_size", 0.01)), # Fallback or calc
            "type": action,
            "price": float(signal["entry_price"]),
            "sl": float(signal["stop_loss_price"]),
            "tp": float(signal["take_profit_price"]),
            "comment": f"Strategy: {signal.get('strategy_id')}",
            "type_time": mt5.ORDER_TIME_GTC, # Good till cancelled
            "type_filling": mt5.ORDER_FILLING_RETURN,
        }
        
        result = mt5.order_send(request)
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            logger.error(f"Order failed: {result.retcode}")
            return False
        
        logger.info(f"Order placed successfully: {result.order}")
        return True
