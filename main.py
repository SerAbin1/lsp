import json
import logging
import sys

# Set up logging to a file
logging.basicConfig(filename="lsp.log", level=logging.DEBUG, filemode="w")


class LSP:
    def __init__(self):
        self.stdin = sys.stdin.buffer
        self.stdout = sys.stdin.buffer

    """
    Content-Length: ...\r\n
    \r\n 
    {
	    "jsonrpc": "2.0",
	    "id": 1,
	    "method": "textDocument/completion",
	    "params": {
		    ...
	    }
    }
    """

    def send_message(self, message):
        """Encodes and sends a message to the client"""
        message_json = json.dumps(message)
        message_bytes = message_json.encode()
        header = f"Content-Length: {len(message_bytes)}\r\n\r\n".encode()
        self.stdout.write(header + message_bytes)
        self.stdout.flush()
        logging.info(f"Sent message: {message_json}")

    def read_message(self):
        """Read and decodes a message from the client"""
        header_lines = {}
        while True:
            line = self.stdin.readline().decode().strip()
            if not line:
                break
            key, value = line.split(": ", 1)
            header_lines[key] = int(value)

        content_length = header_lines.get("Content-Length", 0)
        if not content_length:
            return None

        message_bytes = self.stdin.read(content_length)
        message_json = message_bytes.decode()
        return json.loads(message_json)

    def run(self):
        logging.info("LSP is running")
        while True:
            try:
                request = self.read_message()
                if not request:
                    continue

                method = request.get("method")
                logging.info(f"Recieved method: {method}")

                if method == "initialize":
                    client_info = request["params"]["clientInfo"]
                    logging.info(
                        f"Connected to: {client_info['name']} {client_info.get('version')}"
                    )

                    response = {
                        "jsonrpc": "2.0",
                        "id": request["id"],
                        "result": {"capabilities": {"textDocumentSync": 1}},
                    }
                    self.send_message(response)
                    logging.info("Sent the reply for initialize")
                elif method == "initialized":
                    # This is just a notification, no response needed
                    logging.info("Client is initialized!")
            except Exception as e:
                logging.error(f"An error occurred: {e}", exc_info=True)


if __name__ == "__main__":
    server = LSP()
    server.run()
