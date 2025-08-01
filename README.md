# Gmail and MCP Client Script

A Python script that provides functionality to send emails through Gmail and connect to MCP (Model Context Protocol) servers.

## Features

- 📧 **Gmail Email Sending**: Send emails with attachments using SMTP
- 🔗 **MCP Server Integration**: Connect to and interact with MCP servers
- 📊 **Combined Operations**: Send emails with data retrieved from MCP servers
- ⚙️ **Flexible Configuration**: Support for JSON config files or environment variables
- 🔒 **Secure**: Support for Gmail App Passwords and OAuth2
- 📝 **Comprehensive Logging**: Detailed logging for debugging and monitoring

## Requirements

- Python 3.7+
- Gmail account with App Password enabled (or OAuth2 setup)
- Access to an MCP server (optional for email-only usage)

## Installation

1. Clone or download the script files
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

### Method 1: JSON Configuration File

1. Copy the example configuration:
   ```bash
   cp config.json.example config.json
   ```

2. Edit `config.json` with your credentials:
   ```json
   {
     "gmail": {
       "email": "your-email@gmail.com",
       "password": "your-app-password"
     },
     "mcp": {
       "server_url": "http://your-mcp-server:8080",
       "timeout": 30,
       "headers": {
         "Content-Type": "application/json",
         "Authorization": "Bearer your-token"
       }
     }
   }
   ```

### Method 2: Environment Variables

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your credentials:
   ```bash
   GMAIL_EMAIL=your-email@gmail.com
   GMAIL_PASSWORD=your-app-password
   MCP_SERVER_URL=http://your-mcp-server:8080
   MCP_TIMEOUT=30
   ```

3. Load environment variables (if using python-dotenv):
   ```python
   from dotenv import load_dotenv
   load_dotenv()
   ```

## Gmail Setup

### Getting a Gmail App Password

1. Enable 2-Factor Authentication on your Google account
2. Go to [Google Account Settings](https://myaccount.google.com/)
3. Navigate to Security → 2-Step Verification → App passwords
4. Generate an app password for "Mail"
5. Use this 16-character password in your configuration

### Alternative: OAuth2 Setup

For production applications, consider using OAuth2:

```python
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

# OAuth2 implementation (requires additional setup)
# See Google's documentation for complete OAuth2 setup
```

## Usage Examples

### Basic Email Sending

```python
import asyncio
from email_mcp_client import EmailConfig, GmailSender

# Create email configuration
email_config = EmailConfig(
    email="your-email@gmail.com",
    password="your-app-password"
)

# Create Gmail sender
gmail_sender = GmailSender(email_config)

# Send email
success = gmail_sender.send_email(
    to_email="recipient@example.com",
    subject="Hello from Python!",
    body="This is a test email.",
    is_html=False,
    attachments=["file1.txt", "file2.pdf"]  # Optional
)

if success:
    print("Email sent successfully!")
```

### MCP Server Interaction

```python
import asyncio
from email_mcp_client import MCPConfig, MCPClient

async def mcp_example():
    # Create MCP configuration
    mcp_config = MCPConfig(
        server_url="http://localhost:8080",
        timeout=30
    )
    
    # Use MCP client
    async with MCPClient(mcp_config) as client:
        # Test connection
        if await client.connect():
            print("Connected to MCP server!")
            
            # List available tools
            tools = await client.list_tools()
            print(f"Available tools: {tools}")
            
            # Call a tool
            result = await client.call_tool("example_tool", {"param": "value"})
            print(f"Tool result: {result}")

# Run the async function
asyncio.run(mcp_example())
```

### Combined Email + MCP Operations

```python
import asyncio
from email_mcp_client import EmailMCPClient, load_config

async def combined_example():
    # Load configuration
    email_config, mcp_config = load_config()
    
    # Create combined client
    client = EmailMCPClient(email_config, mcp_config)
    
    # Send email with MCP data
    success = await client.send_email_with_mcp_data(
        to_email="recipient@example.com",
        subject="Daily Report",
        mcp_tool="get_daily_stats",
        mcp_args={"date": "2024-01-15"},
        email_template="Daily Statistics Report:\n\n{data}"
    )
    
    if success:
        print("Report email sent successfully!")

asyncio.run(combined_example())
```

### Running the Main Script

```bash
python email_mcp_client.py
```

## API Reference

### Classes

#### `EmailConfig`
Configuration dataclass for Gmail settings.

**Attributes:**
- `smtp_server`: SMTP server (default: "smtp.gmail.com")
- `smtp_port`: SMTP port (default: 587)
- `email`: Gmail address
- `password`: App password or OAuth token

#### `MCPConfig`
Configuration dataclass for MCP server settings.

**Attributes:**
- `server_url`: MCP server URL
- `timeout`: Request timeout in seconds (default: 30)
- `headers`: HTTP headers dictionary

#### `GmailSender`
Gmail email sender using SMTP.

**Methods:**
- `send_email(to_email, subject, body, is_html=False, attachments=None)`: Send email

#### `MCPClient`
Async client for MCP server communication.

**Methods:**
- `connect()`: Test server connection
- `send_request(endpoint, data)`: Send raw request
- `list_tools()`: Get available tools
- `call_tool(tool_name, arguments)`: Execute tool

#### `EmailMCPClient`
Combined client for email and MCP operations.

**Methods:**
- `send_email_with_mcp_data(to_email, subject, mcp_tool, mcp_args, email_template=None)`: Send email with MCP data

### Functions

#### `load_config(config_file="config.json")`
Load configuration from JSON file or environment variables.

**Returns:** `tuple[EmailConfig, MCPConfig]`

## Error Handling

The script includes comprehensive error handling:

- **Email errors**: SMTP connection issues, authentication failures
- **MCP errors**: Connection timeouts, server errors, invalid responses
- **Configuration errors**: Missing credentials, invalid JSON
- **File errors**: Missing attachments, permission issues

All errors are logged with appropriate detail levels.

## Security Considerations

1. **Never commit credentials** to version control
2. **Use App Passwords** instead of your main Gmail password
3. **Restrict MCP server access** with proper authentication
4. **Use HTTPS** for MCP server connections in production
5. **Validate input data** before sending emails or MCP requests

## Troubleshooting

### Common Issues

**"Authentication failed" error:**
- Verify your Gmail App Password is correct
- Ensure 2FA is enabled on your Google account
- Check if "Less secure app access" is disabled (it should be)

**"Connection refused" to MCP server:**
- Verify the MCP server URL and port
- Check if the server is running
- Verify network connectivity

**"Module not found" errors:**
- Install required dependencies: `pip install -r requirements.txt`
- Check Python version (3.7+ required)

### Debugging

Enable verbose logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is open source. Please check the license file for details.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the error logs
3. Create an issue with detailed information about your setup and the error

---

**Note**: This script is designed for educational and development purposes. For production use, consider implementing additional security measures and error handling.