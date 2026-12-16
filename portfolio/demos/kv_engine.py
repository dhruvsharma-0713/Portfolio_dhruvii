"""KV-Engine, running inside the website.

The command handlers below are copied from my kv-engine repo
(https://github.com/dhruvsharma-0713/kv-engine, kv_server.py) and kept as they
are, quirks included. Two things are different here, because a serverless
function can't hold a TCP server or a file open between requests:

1. No gevent, no socket and no append-only file. Handlers still write their
   RESP replies to a file-like object; here it's an io.BytesIO.
2. The store doesn't live on the server. The browser sends its current store
   with each command and gets the updated one back, so every request is
   independent.
"""
import io
import time

MAX_COMMAND = 200
MAX_KEYS = 100
MAX_VALUE = 100
MAX_STATE_BYTES = 8000


class KeyValueServer:
    def __init__(self, data_store=None, expiry_times=None):
        self.data_store = data_store if data_store is not None else {}
        self.expiry_times = expiry_times if expiry_times is not None else {}
        self.commands = {
            'SET': self.handle_set,
            'GET': self.handle_get,
            'DELETE': self.handle_delete,
            'FLUSH': self.handle_flush,
            'MGET': self.handle_mget,
            'MSET': self.handle_mset,
            'INCR': self.handle_incr,
            'DBSIZE': self.handle_dbsize,
            'KEYS': self.handle_keys
        }

    # --- from kv_server.py, unchanged -------------------------------------

    def handle_set(self, file_obj, key, value, *args):
        key_str = key.decode('utf-8')
        value_str = value.decode('utf-8')
        self.data_store[key_str] = value_str

        # Check for and handle the EX expiry option
        if args and len(args) == 2 and args[0].decode('utf-8').upper() == 'EX':
            try:
                seconds = int(args[1].decode('utf-8'))
                expiry_time = time.time() + seconds
                self.expiry_times[key_str] = expiry_time
            except ValueError:
                pass

        file_obj.write(b"+OK\r\n")

    def handle_delete(self, file_obj, key):
        key = key.decode('utf-8')
        if key in self.data_store:
            del self.data_store[key]
            file_obj.write(b":1\r\n")
        else:
            file_obj.write(b":0\r\n")

    def handle_flush(self, file_obj):
        self.data_store.clear()
        file_obj.write(b"+OK\r\n")

    def handle_get(self, file_obj, key):
        key_str = key.decode('utf-8')

        if key_str in self.expiry_times:
            if time.time() > self.expiry_times[key_str]:
                # If the key has expired, delete it from both dictionaries
                del self.data_store[key_str]
                del self.expiry_times[key_str]

                # Send a "not found" response and exit the function
                file_obj.write(b"$-1\r\n")
                return
        value = self.data_store.get(key_str)
        if value is not None:
            response = f"${len(value)}\r\n{value}\r\n"
            file_obj.write(response.encode('utf-8'))
        else:
            file_obj.write(b"$-1\r\n")

    def handle_mget(self, file_obj, *keys):
        values = []
        for key in keys:
            key_str = key.decode('utf-8')
            values.append(self.data_store.get(key_str))

        response_parts = [f"*{len(values)}\r\n"]
        for value in values:
            if value is None:
                response_parts.append("$-1\r\n")
            else:
                response_parts.append(f"${len(value)}\r\n{value}\r\n")

        file_obj.write("".join(response_parts).encode('utf-8'))

    def handle_mset(self, file_obj, *kv_pairs):
        for i in range(0, len(kv_pairs), 2):
            key = kv_pairs[i].decode('utf-8')
            value = kv_pairs[i + 1].decode('utf-8')
            self.data_store[key] = value
        file_obj.write(b"+OK\r\n")

    def handle_incr(self, file_obj, key):
        key = key.decode('utf-8')
        current_value = self.data_store.get(key, '0')
        try:
            new_value = int(current_value) + 1
            new_value_str = str(new_value)
            self.data_store[key] = new_value_str

            response = f":{new_value_str}\r\n"
            file_obj.write(response.encode('utf-8'))

        except ValueError:
            file_obj.write(b"-ERROR: Value is not an integer or out of range\r\n")
            return

    def handle_dbsize(self, file_obj):
        db_size = len(self.data_store)
        response = f":{db_size}\r\n"
        file_obj.write(response.encode('utf-8'))

    def handle_keys(self, file_obj):
        keys = list(self.data_store.keys())
        response_parts = [f"*{len(keys)}\r\n"]
        for key in keys:
            response_parts.append(f"${len(key)}\r\n{key}\r\n")

        file_obj.write("".join(response_parts).encode('utf-8'))

    # --- the part that replaces handle_client() for one line ----------------

    def run_line(self, line):
        """Same steps as handle_client(), for a single command line."""
        file_obj = io.BytesIO()
        try:
            command, *args = line.strip().split()
            command = command.decode('utf-8').upper()
            handler = self.commands.get(command)
            if handler:
                handler(file_obj, *args)
            else:
                file_obj.write(b"-ERR unknown command\r\n")
        except Exception as e:
            file_obj.write(b"-ERROR: " + str(e).encode('utf-8') + b"\r\n")
        return file_obj.getvalue().decode('utf-8')


class BadInput(ValueError):
    pass


def check_state(state):
    """The store comes from the browser, so treat it as untrusted."""
    if state is None:
        return {}, {}
    if not isinstance(state, dict):
        raise BadInput("state must be an object")
    data = state.get("data", {})
    expiry = state.get("expiry", {})
    if not isinstance(data, dict) or not isinstance(expiry, dict):
        raise BadInput("state.data and state.expiry must be objects")
    if len(data) > MAX_KEYS:
        raise BadInput("too many keys")
    for k, v in data.items():
        if not isinstance(v, str) or len(k) > MAX_VALUE or len(v) > MAX_VALUE:
            raise BadInput("keys and values must be short strings")
    clean_expiry = {}
    for k, v in expiry.items():
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            raise BadInput("expiry times must be numbers")
        clean_expiry[str(k)] = float(v)
    return dict(data), clean_expiry


def parse_resp(raw):
    """Turn a RESP reply into the text redis-cli would show."""
    lines = raw.split("\r\n")
    head = lines[0] if lines else ""
    if head.startswith("+"):
        return head[1:]
    if head.startswith("-"):
        return "(error) " + head[1:]
    if head.startswith(":"):
        return "(integer) " + head[1:]
    if head == "$-1":
        return "(nil)"
    if head.startswith("$"):
        return '"' + lines[1] + '"'
    if head.startswith("*"):
        count = int(head[1:])
        if count == 0:
            return "(empty array)"
        out, i = [], 1
        for n in range(1, count + 1):
            if lines[i] == "$-1":
                out.append(f"{n}) (nil)")
                i += 1
            else:
                out.append(f'{n}) "{lines[i + 1]}"')
                i += 2
        return "\n".join(out)
    return raw


def run(command, state):
    """Run one command against the given store. Returns (raw, pretty, new_state)."""
    if not isinstance(command, str) or not command.strip():
        raise BadInput("type a command")
    if len(command) > MAX_COMMAND:
        raise BadInput(f"keep commands under {MAX_COMMAND} characters")
    data, expiry = check_state(state)
    server = KeyValueServer(data, expiry)
    raw = server.run_line(command.encode("utf-8"))
    if len(server.data_store) > MAX_KEYS:
        raise BadInput(f"the demo store holds at most {MAX_KEYS} keys; try FLUSH")
    if any(len(k) > MAX_VALUE or len(v) > MAX_VALUE for k, v in server.data_store.items()):
        raise BadInput(f"keys and values are limited to {MAX_VALUE} characters here")
    new_state = {"data": server.data_store, "expiry": server.expiry_times}
    return raw, parse_resp(raw), new_state
