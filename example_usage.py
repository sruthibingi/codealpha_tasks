#!/usr/bin/env python3
"""
Example usage of the Gmail and MCP Client Script

This file demonstrates various ways to use the email_mcp_client.py script.
"""

import asyncio
import logging
from email_mcp_client import (
    EmailConfig, MCPConfig, GmailSender, MCPClient, 
    EmailMCPClient, load_config
)

# Configure logging to see what's happening
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def example_1_basic_email():
    """Example 1: Send a basic email"""
    print("\n=== Example 1: Basic Email Sending ===")
    
    # Create email configuration
    email_config = EmailConfig(
        email="your-email@gmail.com",  # Replace with your email
        password="your-app-password"   # Replace with your app password
    )
    
    # Create Gmail sender
    gmail_sender = GmailSender(email_config)
    
    # Send a simple email
    success = gmail_sender.send_email(
        to_email="recipient@example.com",  # Replace with recipient
        subject="Test Email from Python Script",
        body="Hello! This is a test email sent from the Python Gmail/MCP client script.\n\nBest regards,\nYour Python Script",
        is_html=False
    )
    
    if success:
        print("✅ Email sent successfully!")
    else:
        print("❌ Failed to send email")

async def example_2_html_email_with_attachments():
    """Example 2: Send HTML email with attachments"""
    print("\n=== Example 2: HTML Email with Attachments ===")
    
    # Load configuration from file or environment
    try:
        email_config, _ = load_config()
    except:
        print("⚠️  Could not load config. Using example values.")
        email_config = EmailConfig(
            email="your-email@gmail.com",
            password="your-app-password"
        )
    
    gmail_sender = GmailSender(email_config)
    
    # HTML email body
    html_body = """
    <html>
    <body>
        <h2>Python Script Report</h2>
        <p>This is an <b>HTML email</b> sent from Python!</p>
        <ul>
            <li>✅ Email functionality working</li>
            <li>📎 Attachments supported</li>
            <li>🎨 HTML formatting enabled</li>
        </ul>
        <p>Best regards,<br>Your Python Script</p>
    </body>
    </html>
    """
    
    # Send HTML email (note: attachments list can be empty or None if no files)
    success = gmail_sender.send_email(
        to_email="recipient@example.com",
        subject="HTML Report from Python Script",
        body=html_body,
        is_html=True,
        attachments=[]  # Add file paths here if you have attachments
    )
    
    if success:
        print("✅ HTML email sent successfully!")
    else:
        print("❌ Failed to send HTML email")

async def example_3_mcp_server_interaction():
    """Example 3: Interact with MCP server"""
    print("\n=== Example 3: MCP Server Interaction ===")
    
    # Create MCP configuration
    mcp_config = MCPConfig(
        server_url="http://localhost:8080",  # Replace with your MCP server
        timeout=30
    )
    
    try:
        async with MCPClient(mcp_config) as mcp_client:
            # Test connection
            print("🔗 Testing MCP server connection...")
            connected = await mcp_client.connect()
            
            if connected:
                print("✅ Connected to MCP server!")
                
                # List available tools
                print("📋 Listing available tools...")
                tools = await mcp_client.list_tools()
                
                if tools:
                    print(f"🛠️  Available tools: {[tool.get('name', 'Unknown') for tool in tools]}")
                    
                    # Try to call the first tool (if any)
                    if len(tools) > 0:
                        first_tool = tools[0]
                        tool_name = first_tool.get('name', 'unknown')
                        print(f"🚀 Calling tool: {tool_name}")
                        
                        # Call tool with empty arguments (adjust as needed)
                        result = await mcp_client.call_tool(tool_name, {})
                        if result:
                            print(f"📊 Tool result: {result}")
                        else:
                            print("❌ Tool call failed")
                else:
                    print("📭 No tools available")
            else:
                print("❌ Failed to connect to MCP server")
                
    except Exception as e:
        print(f"❌ MCP interaction failed: {str(e)}")

async def example_4_combined_email_mcp():
    """Example 4: Send email with MCP server data"""
    print("\n=== Example 4: Combined Email + MCP ===")
    
    try:
        # Load configuration
        email_config, mcp_config = load_config()
        
        # Create combined client
        client = EmailMCPClient(email_config, mcp_config)
        
        # Email template
        email_template = """
        MCP Server Report
        =================
        
        Generated: {timestamp}
        
        Server Response:
        {data}
        
        ---
        This report was automatically generated by the Python Gmail/MCP client.
        """
        
        # Send email with MCP data
        success = await client.send_email_with_mcp_data(
            to_email="recipient@example.com",
            subject="Automated MCP Server Report",
            mcp_tool="status_check",  # Replace with actual tool name
            mcp_args={"include_details": True},
            email_template=email_template
        )
        
        if success:
            print("✅ Combined email with MCP data sent successfully!")
        else:
            print("❌ Failed to send combined email")
            
    except Exception as e:
        print(f"❌ Combined operation failed: {str(e)}")
        print("💡 Make sure your config.json file exists and contains valid credentials")

async def main():
    """Run all examples"""
    print("🚀 Gmail and MCP Client Examples")
    print("=" * 50)
    
    # Note: These examples use placeholder values
    # You need to update them with your actual credentials and server details
    
    print("\n⚠️  IMPORTANT: Update the email addresses and credentials in this file before running!")
    print("📝 See README.md for setup instructions")
    
    # Uncomment the examples you want to run:
    
    # await example_1_basic_email()
    # await example_2_html_email_with_attachments()
    # await example_3_mcp_server_interaction()
    # await example_4_combined_email_mcp()
    
    print("\n✨ Examples completed!")
    print("💡 Uncomment the example functions above to run them")

if __name__ == "__main__":
    asyncio.run(main())