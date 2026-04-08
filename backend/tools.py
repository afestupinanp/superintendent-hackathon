"""Template tools for the LangChain agent."""
from langchain_core.tools import tool
from langchain_tavily import TavilySearch
import logging
import os
from datetime import datetime
from dotenv import load_dotenv
import resend
import base64
import uuid

load_dotenv()

logger = logging.getLogger(__name__)

# Initialize Tavily Search
tavily_search = TavilySearch(
    max_results=3,
    api_key=os.getenv("TAVILY_API_KEY")
)

# Initialize Resend
resend.api_key = os.getenv("RESEND_API_KEY")


@tool
def web_search(query: str) -> str:
    """
    Search the web for information using Tavily Search API.
    
    Args:
        query: The search query string
        
    Returns:
        Search results as a formatted string
    """
    logger.info(f"web_search called with query: {query}")
    try:
        results = tavily_search.run(query)
        logger.info(f"web_search results: {results}")
        return results
    except Exception as e:
        logger.error(f"Error during web search: {e}")
        return f"Error searching the web: {str(e)}"


@tool
def echo(text: str) -> str:
    """
    Echo back the provided text. (Proof-of-concept tool for testing)
    
    Args:
        text: The text to echo
        
    Returns:
        The echoed text
    """
    logger.info(f"echo called with text: {text}")
    return f"Echo: {text}"


@tool
def get_current_time() -> str:
    """
    Get the current date and time.
    
    Returns:
        Current date and time as a formatted string
    """
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logger.info(f"get_current_time called, returning: {current_time}")
    return f"Current date and time: {current_time}"


@tool
def send_email(to: str, subject: str, html: str) -> str:
    """
    Send an email using Resend API.
    
    Args:
        to: Recipient email address
        subject: Email subject line
        html: HTML content of the email
        
    Returns:
        Confirmation message with email ID or error message
    """
    logger.info(f"send_email called with to: {to}, subject: {subject}")
    try:
        email = resend.Emails.send({
            "from": "onboarding@resend.dev",
            "to": to,
            "subject": subject,
            "html": html,
        })
        logger.info(f"Email sent successfully. ID: {email['id']}")
        return f"Email sent successfully to {to}. Email ID: {email['id']}"
    except Exception as e:
        logger.error(f"Error sending email: {e}")
        return f"Error sending email: {str(e)}"


def generate_ics_content(
    event_title: str,
    start_time: str,
    end_time: str,
    location: str = "",
    description: str = "",
    organizer_email: str = "onboarding@resend.dev"
) -> str:
    """
    Generate iCalendar (.ics) format content for a calendar event.
    
    Args:
        event_title: Title of the event
        start_time: Start time in ISO format (YYYY-MM-DDTHH:MM:SS)
        end_time: End time in ISO format (YYYY-MM-DDTHH:MM:SS)
        location: Event location (optional)
        description: Event description (optional)
        organizer_email: Organizer email address
        
    Returns:
        iCalendar format string (.ics content)
    """
    # Convert ISO format to iCalendar format (YYYYMMDDTHHMMSSZ)
    def format_datetime(iso_str: str) -> str:
        try:
            dt = datetime.fromisoformat(iso_str.replace('Z', '+00:00'))
            return dt.strftime("%Y%m%dT%H%M%SZ")
        except:
            # Fallback if format is already different
            return iso_str.replace("-", "").replace(":", "").replace(" ", "T") + "Z"
    
    uid = str(uuid.uuid4())
    created_time = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    
    ics_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Leanware Hackathon//Calendar Event//EN
CALSCALE:GREGORIAN
METHOD:PUBLISH
BEGIN:VEVENT
UID:{uid}@leanware.dev
DTSTAMP:{created_time}
DTSTART:{format_datetime(start_time)}
DTEND:{format_datetime(end_time)}
SUMMARY:{event_title}
DESCRIPTION:{description}
LOCATION:{location}
ORGANIZER:mailto:{organizer_email}
STATUS:CONFIRMED
SEQUENCE:0
END:VEVENT
END:VCALENDAR"""
    
    return ics_content


@tool
def send_calendar_event(
    to: str,
    event_title: str,
    start_time: str,
    end_time: str,
    location: str = "",
    description: str = ""
) -> str:
    """
    Send a calendar event via email using Resend API in .ics format.
    
    Args:
        to: Recipient email address
        event_title: Title of the calendar event
        start_time: Start time in ISO format (YYYY-MM-DDTHH:MM:SS or YYYY-MM-DD HH:MM:SS)
        end_time: End time in ISO format (YYYY-MM-DDTHH:MM:SS or YYYY-MM-DD HH:MM:SS)
        location: Event location (optional)
        description: Event description (optional)
        
    Returns:
        Confirmation message with email ID or error message
    """
    logger.info(f"send_calendar_event called with to: {to}, event_title: {event_title}")
    try:
        # Generate .ics content
        ics_content = generate_ics_content(
            event_title=event_title,
            start_time=start_time,
            end_time=end_time,
            location=location,
            description=description
        )
        
        # Encode .ics content as base64 for attachment
        ics_base64 = base64.b64encode(ics_content.encode()).decode()
        
        # Create email with calendar attachment
        email_data = {
            "from": "onboarding@resend.dev",
            "to": to,
            "subject": f"Calendar Invitation: {event_title}",
            "html": f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <h2 style="color: #333;">Calendar Invitation</h2>
                <p><strong>Event:</strong> {event_title}</p>
                <p><strong>Start:</strong> {start_time}</p>
                <p><strong>End:</strong> {end_time}</p>
                {f'<p><strong>Location:</strong> {location}</p>' if location else ''}
                {f'<p><strong>Description:</strong> {description}</p>' if description else ''}
                <p style="margin-top: 20px; color: #666; font-size: 12px;">
                    An .ics file is attached to this email. You can import it into your calendar application.
                </p>
            </div>
            """,
            "attachments": [
                {
                    "filename": f"{event_title.replace(' ', '_')}.ics",
                    "content": ics_base64
                }
            ]
        }
        
        # Send email with Resend
        response = resend.Emails.send(email_data)
        logger.info(f"Calendar event sent successfully. ID: {response['id']}")
        return f"Calendar event sent successfully to {to}. Email ID: {response['id']}"
        
    except Exception as e:
        logger.error(f"Error sending calendar event: {e}")
        return f"Error sending calendar event: {str(e)}"




# Export tools as a list for agent initialization
TOOLS = [web_search, echo, get_current_time, send_email, send_calendar_event]
