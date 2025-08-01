#!/usr/bin/env python3
"""
Email and MCP Client Script

This script provides functionality to:
1. Send emails through Gmail using OAuth2 or App Passwords
2. Connect to and interact with MCP (Model Context Protocol) servers

Requirements:
- Gmail API credentials or App Password
- MCP server endpoint
"""

import smtplib
import json
import asyncio
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import Optional, Dict, Any, List
from pathlib import Path
import os
from dataclasses import dataclass
import aiohttp
import ssl

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class EmailConfig:
    """Configuration for Gmail email sending"""
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    email: str = ""
    password: str = ""  # App password or OAuth token
    
@dataclass
class MCPConfig:
    """Configuration for MCP server connection"""
    server_url: str = ""
    timeout: int = 30
    headers: Dict[str, str] = None
    
    def __post_init__(self):
        if self.headers is None:
            self.headers = {"Content-Type": "application/json"}

class GmailSender:
    """Gmail email sender using SMTP"""
    
    def __init__(self, config: EmailConfig):
        self.config = config
        
    def send_email(self, 
                   to_email: str, 
                   subject: str, 
                   body: str, 
                   is_html: bool = False,
                   attachments: Optional[List[str]] = None) -> bool:
        """
        Send an email through Gmail
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Email body content
            is_html: Whether the body is HTML formatted
            attachments: List of file paths to attach
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.config.email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Add body
            if is_html:
                msg.attach(MIMEText(body, 'html'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            # Add attachments if any
            if attachments:
                for file_path in attachments:
                    if os.path.isfile(file_path):
                        with open(file_path, "rb") as attachment:
                            part = MIMEBase('application', 'octet-stream')
                            part.set_payload(attachment.read())
                            
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f'attachment; filename= {os.path.basename(file_path)}'
                        )
                        msg.attach(part)
                    else:
                        logger.warning(f"Attachment file not found: {file_path}")
            
            # Connect to server and send email
            server = smtplib.SMTP(self.config.smtp_server, self.config.smtp_port)
            server.starttls()
            server.login(self.config.email, self.config.password)
            
            text = msg.as_string()
            server.sendmail(self.config.email, to_email, text)
            server.quit()
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return False

class MCPClient:
    """Client for connecting to MCP servers"""
    
    def __init__(self, config: MCPConfig):
        self.config = config
        self.session: Optional[aiohttp.ClientSession] = None
        
    async def __aenter__(self):
        """Async context manager entry"""
        connector = aiohttp.TCPConnector(ssl=ssl.create_default_context())
        timeout = aiohttp.ClientTimeout(total=self.config.timeout)
        self.session = aiohttp.ClientSession(
            connector=connector,
            timeout=timeout,
            headers=self.config.headers
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def connect(self) -> bool:
        """
        Test connection to MCP server
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            if not self.session:
                raise RuntimeError("Client not initialized. Use async context manager.")
                
            async with self.session.get(f"{self.config.server_url}/health") as response:
                if response.status == 200:
                    logger.info("Successfully connected to MCP server")
                    return True
                else:
                    logger.error(f"MCP server returned status: {response.status}")
                    return False
                    
        except Exception as e:
            logger.error(f"Failed to connect to MCP server: {str(e)}")
            return False
    
    async def send_request(self, endpoint: str, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Send a request to the MCP server
        
        Args:
            endpoint: API endpoint (e.g., '/tools/list', '/resources/read')
            data: Request payload
            
        Returns:
            dict: Response data or None if failed
        """
        try:
            if not self.session:
                raise RuntimeError("Client not initialized. Use async context manager.")
                
            url = f"{self.config.server_url.rstrip('/')}/{endpoint.lstrip('/')}"
            
            async with self.session.post(url, json=data) as response:
                if response.status == 200:
                    result = await response.json()
                    logger.info(f"MCP request successful: {endpoint}")
                    return result
                else:
                    error_text = await response.text()
                    logger.error(f"MCP request failed: {response.status} - {error_text}")
                    return None
                    
        except Exception as e:
            logger.error(f"Failed to send MCP request: {str(e)}")
            return None
    
    async def list_tools(self) -> Optional[List[Dict[str, Any]]]:
        """
        List available tools from MCP server
        
        Returns:
            list: List of available tools or None if failed
        """
        response = await self.send_request("/tools/list", {})
        if response and "tools" in response:
            return response["tools"]
        return None
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Call a specific tool on the MCP server
        
        Args:
            tool_name: Name of the tool to call
            arguments: Tool arguments
            
        Returns:
            dict: Tool response or None if failed
        """
        data = {
            "name": tool_name,
            "arguments": arguments
        }
        return await self.send_request("/tools/call", data)

class EmailMCPClient:
    """Combined client for email sending and MCP server interaction"""
    
    def __init__(self, email_config: EmailConfig, mcp_config: MCPConfig):
        self.gmail_sender = GmailSender(email_config)
        self.mcp_config = mcp_config
        
    async def send_email_with_mcp_data(self, 
                                       to_email: str, 
                                       subject: str, 
                                       mcp_tool: str, 
                                       mcp_args: Dict[str, Any],
                                       email_template: str = None) -> bool:
        """
        Send an email with data retrieved from MCP server
        
        Args:
            to_email: Recipient email
            subject: Email subject
            mcp_tool: MCP tool to call for data
            mcp_args: Arguments for the MCP tool
            email_template: Template for email body (uses {data} placeholder)
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            async with MCPClient(self.mcp_config) as mcp_client:
                # Connect to MCP server
                if not await mcp_client.connect():
                    logger.error("Failed to connect to MCP server")
                    return False
                
                # Call MCP tool
                mcp_response = await mcp_client.call_tool(mcp_tool, mcp_args)
                if not mcp_response:
                    logger.error("Failed to get data from MCP server")
                    return False
                
                # Format email body
                if email_template:
                    email_body = email_template.format(data=json.dumps(mcp_response, indent=2))
                else:
                    email_body = f"MCP Server Response:\n\n{json.dumps(mcp_response, indent=2)}"
                
                # Send email
                return self.gmail_sender.send_email(to_email, subject, email_body)
                
        except Exception as e:
            logger.error(f"Failed to send email with MCP data: {str(e)}")
            return False

def load_config(config_file: str = "config.json") -> tuple[EmailConfig, MCPConfig]:
    """
    Load configuration from JSON file
    
    Args:
        config_file: Path to configuration file
        
    Returns:
        tuple: (EmailConfig, MCPConfig)
    """
    try:
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config_data = json.load(f)
            
            email_config = EmailConfig(
                email=config_data.get("gmail", {}).get("email", ""),
                password=config_data.get("gmail", {}).get("password", "")
            )
            
            mcp_config = MCPConfig(
                server_url=config_data.get("mcp", {}).get("server_url", ""),
                timeout=config_data.get("mcp", {}).get("timeout", 30),
                headers=config_data.get("mcp", {}).get("headers", {})
            )
            
            return email_config, mcp_config
        else:
            logger.warning(f"Config file {config_file} not found. Using environment variables.")
            
            email_config = EmailConfig(
                email=os.getenv("GMAIL_EMAIL", ""),
                password=os.getenv("GMAIL_PASSWORD", "")
            )
            
            mcp_config = MCPConfig(
                server_url=os.getenv("MCP_SERVER_URL", ""),
                timeout=int(os.getenv("MCP_TIMEOUT", "30"))
            )
            
            return email_config, mcp_config
            
    except Exception as e:
        logger.error(f"Failed to load configuration: {str(e)}")
        raise

async def main():
    """Main function demonstrating usage"""
    try:
        # Load configuration
        email_config, mcp_config = load_config()
        
        # Validate configuration
        if not email_config.email or not email_config.password:
            logger.error("Gmail credentials not configured")
            return
            
        if not mcp_config.server_url:
            logger.error("MCP server URL not configured")
            return
        
        # Create combined client
        client = EmailMCPClient(email_config, mcp_config)
        
        # Example 1: Send simple email
        logger.info("Sending simple email...")
        success = client.gmail_sender.send_email(
            to_email="recipient@example.com",
            subject="Test Email from Python Script",
            body="This is a test email sent from the Python Gmail/MCP client script."
        )
        
        if success:
            logger.info("Simple email sent successfully")
        
        # Example 2: Test MCP connection and list tools
        logger.info("Testing MCP server connection...")
        async with MCPClient(mcp_config) as mcp_client:
            if await mcp_client.connect():
                tools = await mcp_client.list_tools()
                if tools:
                    logger.info(f"Available MCP tools: {[tool.get('name', 'Unknown') for tool in tools]}")
                else:
                    logger.info("No tools available or failed to retrieve tools")
        
        # Example 3: Send email with MCP data (uncomment and modify as needed)
        # logger.info("Sending email with MCP data...")
        # success = await client.send_email_with_mcp_data(
        #     to_email="recipient@example.com",
        #     subject="MCP Server Data Report",
        #     mcp_tool="example_tool",
        #     mcp_args={"param1": "value1"},
        #     email_template="Here's the data from the MCP server:\n\n{data}"
        # )
        
    except Exception as e:
        logger.error(f"Main execution failed: {str(e)}")

if __name__ == "__main__":
    asyncio.run(main())