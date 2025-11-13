from datetime import datetime, timedelta
import re
 

def parse_date(date_str):
    today = datetime.today().date()
    months = {
        "jan": "01", "feb": "02", "mar": "03", "apr": "04", "may": "05", "jun": "06",
        "jul": "07", "aug": "08", "sep": "09", "oct": "10", "nov": "11", "dec": "12",
        "january": "01", "february": "02", "march": "03", "april": "04", "june": "06",
        "july": "07", "august": "08", "september": "09", "october": "10", "november": "11", "december": "12"
    }

    if date_str.lower() == "today":
        return today
    elif date_str.lower() == "tomorrow":
        return today + timedelta(days=1)
    elif date_str.lower() == "day after tomorrow":
        return today + timedelta(days=2)
    elif date_str.lower() == "yesterday":
        return "Wrong date. You cannot take past dates."
    else:
        try:
            entered_date = datetime.strptime(date_str, "%d-%m-%Y").date()
            if entered_date < today:
                return "Wrong date. You cannot take past dates."
            return entered_date
        except ValueError:
            pass
        
        
        match = re.match(r"(\d{1,2})\s([a-zA-Z]+)", date_str)
        if not match:
            match = re.match(r"([a-zA-Z]+)\s(\d{1,2})", date_str)
        
        if match:
            part1, part2 = match.groups()
            if part1.isdigit():
                day = part1
                month_str = part2
            else:
                day = part2
                month_str = part1
            
            month_str = month_str[:3].lower()
            if month_str in months:
                month = months[month_str]
                try:
                    entered_date = datetime.strptime(f"{day}-{month}-{today.year}", "%d-%m-%Y").date()
                    if entered_date < today:
                        return "Wrong date. You cannot take past dates."
                    return entered_date
                except ValueError:
                    return "Enter a valid date."
        
        return "Enter a valid date."

def date_validate(data):
    checkin_date = data.get('sessionInfo', {}).get('parameters', {}).get('checkindate')
    checkin_year = int(checkin_date.get('year'))
    checkin_month = int(checkin_date.get('month'))
    checkin_day = int(checkin_date.get('day'))
    
    date_str = f"{checkin_year}-{checkin_month}-{checkin_day}"
    entered_date = parse_date(date_str)
    
    if isinstance(entered_date, str):
        return entered_date
    else:
        return entered_date.strftime('%d-%m-%Y')
    
def parse_date_updated(date_str):
    current_year = datetime.now().year
    today = datetime.now()
    
    # Handle special cases like "today", "tomorrow", "day after tomorrow"
    special_dates = {
        "today": today,
        "tomorrow": today + timedelta(days=1),
        "day after tomorrow": today + timedelta(days=2)
    }
    
    # Check if the input matches any special date phrases
    if date_str.lower() in special_dates:
        special_date = special_dates[date_str.lower()]
        return f'{special_date.year:04d}-{special_date.month:02d}-{special_date.day:02d}'

    # Fix abbreviation for September
    date_str = date_str.replace('Sept', 'Sep')
    
    # Patterns
    patterns = [
        r'\b(0?[1-9]|[12][0-9]|3[01])[\/\\](0?[1-9]|1[0-2])[\/\\](\d{2,4})\b',  # Pattern 1: DD/MM/YYYY
        r'\b(today|tomorrow|day\s+after\s+tomorrow)\b',  # Pattern 2: Special phrases
        r'\b(\d{1,2})(st|nd|rd|th)?\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b',  # Pattern 3: D MMM or D(st|nd|rd|th) MMM
        r'\b(\d{4})-(\d{2})-(\d{2})\b',  # Pattern 4: YYYY-MM-DD (ISO)
        r'\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+(?:0?[1-9]|[12][0-9]|3[01])\b',  # Pattern 5: Month DD
        r'\b(0?[1-9]|[12][0-9]|3[01])\s+(January|February|March|April|May|June|July|August|September|October|November|December)\b',  # Pattern 6: DD Month (full month name)
        r'\b(0?[1-9]|[12][0-9]|3[01])(st|nd|rd|th)?\s+(January|February|March|April|May|June|July|August|September|October|November|December)\b'  # Pattern 7: D(st|nd|rd|th) Month (full month name)
    ]
    
    for pattern in patterns:
        match = re.match(pattern, date_str, re.IGNORECASE)
        if match:
            try:
                if pattern == patterns[0]:  # Pattern 1: DD/MM/YYYY
                    day, month, year = match.groups()
                    day = int(day)
                    month = int(month)
                    year = int(year) if len(year) == 4 else current_year
                    datetime(year, month, day)  # Validate date
                    return f'{year:04d}-{month:02d}-{day:02d}'
                elif pattern == patterns[1]:  # Pattern 2: Special phrases
                    return f'{special_dates[match.group(1).lower()].year:04d}-{special_dates[match.group(1).lower()].month:02d}-{special_dates[match.group(1).lower()].day:02d}'
                elif pattern == patterns[2]:  # Pattern 3: D MMM or D(st|nd|rd|th) MMM
                    day, _, month = match.groups()
                    day = int(day)
                    date_obj = datetime.strptime(f"{day} {month} {current_year}", "%d %b %Y")
                    return f'{date_obj.year:04d}-{date_obj.month:02d}-{date_obj.day:02d}'
                elif pattern == patterns[3]:  # Pattern 4: YYYY-MM-DD (ISO)
                    year, month, day = match.groups()
                    return f'{int(year):04d}-{int(month):02d}-{int(day):02d}'
                elif pattern == patterns[4]:  # Pattern 5: Month DD
                    date_obj = datetime.strptime(date_str, "%B %d")
                    return f'{current_year}-{date_obj.month:02d}-{date_obj.day:02d}'
                elif pattern == patterns[5]:  # Pattern 6: DD Month (full month name)
                    day, month = match.groups()
                    day = int(day)
                    date_obj = datetime.strptime(f"{day} {month} {current_year}", "%d %B %Y")
                    return f'{date_obj.year:04d}-{date_obj.month:02d}-{date_obj.day:02d}'
                elif pattern == patterns[6]:  # Pattern 7: D(st|nd|rd|th) Month (full month name)
                    day, _, month = match.groups()
                    day = int(day)
                    date_obj = datetime.strptime(f"{day} {month} {current_year}", "%d %B %Y")
                    return f'{date_obj.year:04d}-{date_obj.month:02d}-{date_obj.day:02d}'
            except ValueError:
                return None
    
    # If no patterns match, return an error message
    return None