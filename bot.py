import os
import discord
from discord.ext import commands
import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import asyncio
from keep_alive import start_server

# Common timezone abbreviations mapped to standard IANA timezones
TZ_ALIASES = {
    # North America
    "ET": "America/New_York", "EST": "America/New_York", "EDT": "America/New_York",
    "CT": "America/Chicago", "CST": "America/Chicago", "CDT": "America/Chicago",
    "MT": "America/Denver", "MST": "America/Denver", "MDT": "America/Denver",
    "PT": "America/Los_Angeles", "PST": "America/Los_Angeles", "PDT": "America/Los_Angeles",
    # South America
    "BRT": "America/Sao_Paulo", "ART": "America/Argentina/Buenos_Aires",
    # Europe
    "UK": "Europe/London", "GMT": "Europe/London", "BST": "Europe/London",
    "CET": "Europe/Paris", "CEST": "Europe/Paris", "WEST": "Europe/Lisbon",
    # Russia
    "KALT": "Europe/Kaliningrad", "MSK": "Europe/Moscow", "SAMT": "Europe/Samara",
    "YEKT": "Asia/Yekaterinburg", "OMST": "Asia/Omsk", "KRAT": "Asia/Krasnoyarsk",
    "NOVT": "Asia/Novosibirsk", "IRKT": "Asia/Irkutsk", "YAKT": "Asia/Yakutsk",
    "VLAT": "Asia/Vladivostok", "MAGT": "Asia/Magadan", "PETT": "Asia/Kamchatka",
    # Asia & Oceania
    "IST": "Asia/Kolkata", "JST": "Asia/Tokyo", "KST": "Asia/Seoul",
    "AEST": "Australia/Sydney", "AEDT": "Australia/Sydney",
    # Universal
    "UTC": "UTC"
}

# The Complete 2026-2027 Awards Season Calendar (sorted chronologically)
awards_data = [
    {"date": "Nov 08", "event": "Critics Choice Documentary Award Winners (CCDA) - 7pm ET ✅"},
    {"date": "Nov 12", "event": "Cinema Eye Honors Feature Nominations (CEH) - 1pm ET ✅"},
    {"date": "Nov 14", "event": "European Film Award Nominations (EFA) ✅"},
    {"date": "Nov 15", "event": "Governors Awards (AMPAS) ✅"},
    {"date": "Nov 16", "event": "Golden Globe TV & Podcast Nomination Voting Begins (GG) ✅"},
    {"date": "Nov 16", "event": "Grammy Awards Nominations Announcement (GRAMMY) ✅"},
    {"date": "Nov 17", "event": "International Documentary Association Nominations (IDA) ✅"},
    {"date": "Nov 18", "event": "Hollywood Music in Media Award Winners (HMMA) ✅"},
    {"date": "Nov 23", "event": "AARP Awards Nominees (AARP) - 12pm ET ✅"},
    {"date": "Nov 23", "event": "Critics Choice Award BTL Shortlists (CCA) - 12pm ET ✅"},
    {"date": "Nov 24", "event": "Golden Globe Film Nomination Voting Begins (GG) ✅"},
    {"date": "Nov 24", "event": "British Independent Film Award Craft Winners (BIFA) ✅"},
    {"date": "Nov 30", "event": "Gotham Award Winners (GOTHAM) - 7pm ET ✅"},
    {"date": "Dec 01", "event": "New York Film Critics Circle Winners (NYFCC) - 9am ET ✅"},
    {"date": "Dec 02", "event": "Kansas City Film Critics Circle Nominations (KCFCC) - 8am ET ✅"},
    {"date": "Dec 02", "event": "Atlanta Film Critics Circle Winners (AFCC) - 9am ET ✅"},
    {"date": "Dec 02", "event": "Independent Spirit Award Nominations (SPIRIT) - 11am ET ✅"},
    {"date": "Dec 02", "event": "Astra Film Awards Nominations (ASTRA) - 12pm ET ✅"},
    {"date": "Dec 02", "event": "National Board of Review Winners (NBR) - 2:30pm ET ✅"},
    {"date": "Dec 03", "event": "AFI Top 10 Films of 2026 (AFI) ✅"},
    {"date": "Dec 04", "event": "Critics Choice Award Nominations (CCA) - 12pm ET ✅"},
    {"date": "Dec 04", "event": "Michigan Movie Critics Guild Nominations (MMCG) - 12pm ET ✅"},
    {"date": "Dec 04", "event": "Actors on Actors: Amanda Seyfried and Seth Rogen (AOA) - 4pm ET ✅"},
    {"date": "Dec 04", "event": "International Documentary Association Winners (IDA) - 9:30pm ET ✅"},
    {"date": "Dec 04", "event": "BAFTA Longlist Voting Begins (BAFTA) ✅"},
    {"date": "Dec 04", "event": "Golden Globe Film Nomination Voting Ends (GG) ✅"},
    {"date": "Dec 05", "event": "Actors on Actors: Glenn Close and John Malkovich (AOA) - 4pm ET ✅"},
    {"date": "Dec 05", "event": "Washington DC Area Film Critics Association Nominations (WAFCA) - 6pm ET ✅"},
    {"date": "Dec 06", "event": "Los Angeles Film Critics Association Winners (LAFCA) - 12:30pm ET ✅"},
    {"date": "Dec 06", "event": "Kansas City Film Critics Circle Winners (KCFCC) - 3pm ET ✅"},
    {"date": "Dec 06", "event": "Washington DC Area Film Critics Association Winners (WAFCA) - 3pm ET ✅"},
    {"date": "Dec 06", "event": "British Independent Film Award Winners (BIFA) - 3:30pm ET ✅"},
    {"date": "Dec 06", "event": "Actors on Actors: Sylvester Stallone and Anthony Ippolito (AOA) - 4pm ET ✅"},
    {"date": "Dec 07", "event": "Golden Globe Nominations (GG) - 7:55am ET ✅"},
    {"date": "Dec 07", "event": "Oscar Shortlist Voting Begins (AMPAS) – 12pm ET ✅"},
    {"date": "Dec 07", "event": "New York Film Critics Online Nominations (NYFCO) – 12pm ET ✅"},
    {"date": "Dec 07", "event": "Michigan Movie Critics Guild Winners (MMCG) - 12pm ET ✅"},
    {"date": "Dec 07", "event": "Seattle Film Critics Society Nominations (SFCS) - 12pm ET ✅"},
    {"date": "Dec 07", "event": "Matt Damon and Emily Blunt (AOA) - 4pm ET ✅"},
    {"date": "Dec 08", "event": "Chicago Film Critics Association Nominations (CFCA) - 1pm ET ✅"},
    {"date": "Dec 08", "event": "Producers Guild of America Documentary Nominations (PGA) - 1pm ET ✅"},
    {"date": "Dec 08", "event": "Actors on Actors: Andrew Garfield and Jesse Eisenberg (AOA) - 4pm ET ✅"},
    {"date": "Dec 09", "event": "Australian Academy of Cinema and Television Arts Awards Nominations (AACTA) - 10am ET ✅"},
    {"date": "Dec 09", "event": "African American Film Critics Association Award Winners (AAFCA) - 12pm ET ✅"},
    {"date": "Dec 09", "event": "Actors on Actors: Léa Seydoux and Adèle Exarchopoulos (AOA) - 4pm ET ✅"},
    {"date": "Dec 10", "event": "Alliance Of Women Film Journalists EDA Award Nominations (AWFJ) - 10am ET ✅"},
    {"date": "Dec 10", "event": "Austin Film Critics Association Nominations (AFCA) - 10am ET ✅"},
    {"date": "Dec 10", "event": "Actors on Actors: Jessica Lange and Inde Navarrette (AOA) - 4pm ET ✅"},
    {"date": "Dec 10", "event": "San Francisco Bay Area Film Critics Circle Award Nominations (SFBAFCC) - 6pm ET ✅"},
    {"date": "Dec 10", "event": "Chicago Film Critics Association Winners (CFCA) - 9pm ET ✅"},
    {"date": "Dec 11", "event": "The Lumière Awards Nominations (TLA) - 5am ET ✅"},
    {"date": "Dec 11", "event": "San Diego Film Critics Society Nominations (SDFCS) - 3pm ET ✅"},
    {"date": "Dec 11", "event": "Actors on Actors: Olivia Wilde and Sebastian Stan (AOA) - 4pm ET ✅"},
    {"date": "Dec 11", "event": "Oscar Shortlist Voting Ends (AMPAS) – 8pm ET ✅"},
    {"date": "Dec 12", "event": "Actors on Actors: Jaafar Jackson and John Leguizamo (AOA) - 4pm ET ✅"},
    {"date": "Dec 13", "event": "Boston Society of Film Critics Winners (BSFC) - 10:30am ET ✅"},
    {"date": "Dec 13", "event": "Toronto Film Critics Association Winners (TFCA) - 12:00pm ET ✅"},
    {"date": "Dec 13", "event": "San Francisco Bay Area Film Critics Circle Award Winners (SFBAFCC) - 4pm ET ✅"},
    {"date": "Dec 13", "event": "Actors on Actors: Jordan Firstman and Guitarricadelafuente (AOA) - 4pm ET ✅"},
    {"date": "Dec 13", "event": "St. Louis Film Critics Association Nominations (STLFCA) - 11:00pm ET ✅"},
    {"date": "Dec 14", "event": "Indiana Film Journalists Association Nominations (IFJA) - 8am ET ✅"},
    {"date": "Dec 14", "event": "New York Film Critics Online Winners (NYFCO) - 11am ET ✅"},
    {"date": "Dec 14", "event": "Seattle Film Critics Society Winners (SFCS) - 12pm ET ✅"},
    {"date": "Dec 14", "event": "Las Vegas Film Critics Society Nominations (LVFCS) - 2pm ET ✅"},
    {"date": "Dec 14", "event": "Florida Film Critics Circle Nominations (FFCC) - 2pm ET ✅"},
    {"date": "Dec 14", "event": "Southeastern Film Critics Association Winners (SEFCA) - 3pm ET ✅"},
    {"date": "Dec 14", "event": "San Diego Film Critics Society Winners (SDFCS) - 4pm ET ✅"},
    {"date": "Dec 14", "event": "Writers Guild of America Nomination Voting Begins (WGA) - 4pm ET ✅"},
    {"date": "Dec 14", "event": "Directors Guild of America Nomination Voting Begins (DGA) - 4pm ET ✅"},
    {"date": "Dec 14", "event": "Actor Award Nomination Voting Begins (ACTOR) - 4pm ET ✅"},
    {"date": "Dec 14", "event": "Actors on Actors: Pedro Pascal and Penelope Cruz (AOA) - 4pm ET ✅"},
    {"date": "Dec 14", "event": "Pandora International Film Critics Nominations (PIFC) - 6pm ET ✅"},
    {"date": "Dec 14", "event": "Phoenix Critics Circle Nominations (PCC) - 8pm ET ✅"},
    {"date": "Dec 15", "event": "Goya Awards Nominations (GOYA) - 7am ET ✅"},
    {"date": "Dec 15", "event": "Oscar Shortlists (AMPAS) - 2pm ET ✅"},
    {"date": "Dec 15", "event": "Actors on Actors: Andrew Scott and Julianne Moore (AOA) - 4pm ET ✅"},
    {"date": "Dec 16", "event": "Satellite Award Nominations (IPA) - 7am ET ✅"},
    {"date": "Dec 16", "event": "Dallas Fort-Worth Film Critics Association Winners (DFWFCA) - 9am ET ✅"},
    {"date": "Dec 16", "event": "Society of Composers and Lyricists Nominations (SCL) - 12pm ET ✅"},
    {"date": "Dec 16", "event": "Casting Society of America Artios Film Nominations (CSA) - 12pm ET ✅"},
    {"date": "Dec 16", "event": "Directors on Directors: Los Javis and Olivia Wilde (DOD) - 12pm ET ✅"},
    {"date": "Dec 16", "event": "Astra Creative Film Award Winners (ASTRA) - 10pm ET ✅"},
    {"date": "Dec 17", "event": "Black Reel Awards Nominations (BRA)- 12am ET ✅"},
    {"date": "Dec 17", "event": "London Film Critics Circle Nominations (LFCC) - 7am ET ✅"},
    {"date": "Dec 17", "event": "Austin Film Critics Winners (AFCA) - 11am ET  ✅"},
    {"date": "Dec 17", "event": "Directors on Directors: Denis Villeneuve and Lance Oppenheim (DOD) - 12pm ET ✅"},
    {"date": "Dec 17", "event": "Phoenix Critics Circle Winners (PCC) - 8pm ET ✅"},
    {"date": "Dec 18", "event": "Dublin Film Critics Circle Winners (DFCC) - 7am ET ✅"},
    {"date": "Dec 18", "event": "Costume Designers Guild Nominations (CDG) - 9am ET ✅"},
    {"date": "Dec 18", "event": "Online Association of Female Film Critics Nominations (OAFFC) - 10am ET ✅"},
    {"date": "Dec 18", "event": "Women Film Critics Circle Winners (WFCC) - 11am ET ✅"},
    {"date": "Dec 18", "event": "Directors on Directors: Lord & Miller and Greta Gerwig (DOD) - 11am ET ✅"},
    {"date": "Dec 18", "event": "Georgia Film Critics Association Nominations (GAFCA) 11:30am ET ✅"},
    {"date": "Dec 18", "event": "Florida Film Critics Circle Winners (FFCC) - 11:30am ET ✅"},
    {"date": "Dec 18", "event": "Las Vegas Film Critics Society Winners (LVFCS) - 12pm ET ✅"},
    {"date": "Dec 18", "event": "Utah Film Critics Association Nominations (UFCA) ✅"},
    {"date": "Dec 18", "event": "Golden Globe Winner Voting Begins (GG) ✅"},
    {"date": "Dec 19", "event": "Minnesota Film Critics Association Nominations (MNFCA) 11am ET ✅"},
    {"date": "Dec 19", "event": "Directors on Directors: Chris Rock and Curry Barker (DOD) - 11am ET ✅"},
    {"date": "Dec 19", "event": "Boston Online Film Critics Association Winners (BOFCA) - 1pm ET ✅"},
    {"date": "Dec 19", "event": "Philadelphia Film Critics Circle Awards (PFCC) - 4pm ET ✅"},
    {"date": "Dec 20", "event": "St. Louis Film Critics Association Winners (STLFCA) - 10am ET ✅"},
    {"date": "Dec 21", "event": "Producers Guild of America Nomination Voting Begins (PGA) ✅"},
    {"date": "Dec 21", "event": "Indiana Film Journalists Association Winners (IFJA) - 8am ET ✅"},
    {"date": "Dec 21", "event": "Phoenix Film Critics Society Winners (PFCS) - 8am ET ✅"},
    {"date": "Dec 21", "event": "Makeup Artists and Hair Stylists Guild Nominations (MUAHS) - 9am ET ✅"},
    {"date": "Dec 21", "event": "Pandora International Film Critics Winners (PIFC) - 4pm ET ✅"},
    {"date": "Dec 21", "event": "Online Association of Female Film Critics Winners (OAFFC) - 6pm ET ✅"},
    {"date": "Dec 22", "event": "Black Film Critics Circle Winners (BFCC) - 12pm ET ✅"},
    {"date": "Dec 22", "event": "New Mexico Film Critics Winners (NMFC) - 5pm ET ✅"},
    {"date": "Dec 23", "event": "New Jersey Film Critics Circle Nominees (NJFCC) - 10am ET ✅"},
    {"date": "Dec 23", "event": "Greater Western New York Film Critics Association Nominations (GWNYFCA) - 1pm ET ✅"},
    {"date": "Dec 24", "event": "Central California Critics Association Nominations (CCCA) - 3pm ET ✅"},
    {"date": "Dec 26", "event": "Minnesota Film Critics Association Winners (MNFCA) - 1pm ET ✅"},
    {"date": "Dec 28", "event": "Georgia Film Critics Association Winners (GAFCA) - 7am ET ✅"},
    {"date": "Dec 29", "event": "BAFTA Longlist Voting Ends – Acting Categories (BAFTA) ✅"},
    {"date": "Dec 29", "event": "North Texas Film Critics Association Winners (NTFCA) - 10am ET ✅"},
    {"date": "Dec 29", "event": "Black Movie Hall of Fame Award Winners (BMHOF) - 12pm ET ✅"},
    {"date": "Dec 29", "event": "Astra Film Awards Honorees (ASTRA) - 1pm ET ✅"},
    {"date": "Dec 30", "event": "Writers Guild of America Nomination Voting Ends (WGA) ✅"},
    {"date": "Dec 30", "event": "UK Film Critics Association Winners (UKFCA) - 11:30am ET ✅"},
    {"date": "Dec 30", "event": "Portland Critics Association Nominations (PCA) - 7pm ET ✅"},
    {"date": "Dec 31", "event": "New Jersey Film Critics Circle Winners (NJFCC) - 10am ET ✅"},
    {"date": "Dec 31", "event": "Oklahoma Film Critics Circle Winners (OFCC) - 11am ET ✅"},
    {"date": "Dec 31", "event": "Central California Critics Association Winners (CCCA) - 3pm ET ✅"},
    {"date": "Jan 02", "event": "Golden Globe Winner Voting Ends (GG)"},
    {"date": "Jan 03", "event": "National Society of Film Critics Awards (NSFC)"},
    {"date": "Jan 03", "event": "Critics Choice Award Winners (CCA) - 7pm ET"},
    {"date": "Jan 03", "event": "Actor Award Nomination Voting Ends (ACTOR) - 8pm ET"},
    {"date": "Jan 04", "event": "Set Decorators Society of America Nominations (SDSA)"},
    {"date": "Jan 04", "event": "Chicago Indie Critics Windie Award Nominations (CIC)"},
    {"date": "Jan 04", "event": "BAFTA Longlist Voting Ends – All Other Categories (BAFTA)"},
    {"date": "Jan 05", "event": "Music City Film Critics Association Nominations (MCFCA)"},
    {"date": "Jan 05", "event": "New York Film Critics Circle Awards Ceremony (NYFCC)"},
    {"date": "Jan 06", "event": "Actor Award Nominations (ACTOR)"},
    {"date": "Jan 06", "event": "Astra Film Awards Winners (ASTRA) - 10pm ET"},
    {"date": "Jan 06", "event": "Directors Guild of America TV, Commercials & Documentary Nominations (DGA)"},
    {"date": "Jan 06", "event": "Directors Guild of America Feature Nomination Voting Ends (DGA)"},
    {"date": "Jan 07", "event": "Columbus Film Critics Association Awards (COFCA)"},
    {"date": "Jan 07", "event": "Directors Guild of America Feature Nominations (DGA)"},
    {"date": "Jan 07", "event": "Directors Guild of America Winner Voting Begins (DGA)"},
    {"date": "Jan 07", "event": "Palm Springs International Film Awards Ceremony (PSIFA)"},
    {"date": "Jan 07", "event": "Hawaii Film Critics Society Nominations (HFCS)"},
    {"date": "Jan 07", "event": "NAACP Image Awards Nominations (NAACP)"},
    {"date": "Jan 07", "event": "Art Directors Guild Nominations (ADG)"},
    {"date": "Jan 07", "event": "BAFTA Longlists (BAFTA)"},
    {"date": "Jan 07", "event": "Producers Guild of America Nomination Voting Ends (PGA)"},
    {"date": "Jan 07", "event": "Dorian Award Nominations (GALECA)"},
    {"date": "Jan 08", "event": "Critics Association of Central Florida Winners (CACF)"},
    {"date": "Jan 08", "event": "Portland Critics Association Winners (PCA)"},
    {"date": "Jan 08", "event": "Producers Guild of America Nominations (PGA)"},
    {"date": "Jan 08", "event": "Writers Guild of America Nominations (WGA)"},
    {"date": "Jan 08", "event": "Association of Motion Picture Sound Feature Film Nominations (AMPS)"},
    {"date": "Jan 08", "event": "American Film Institute Awards Luncheon (AFI)"},
    {"date": "Jan 09", "event": "AARP Awards Winners (AARP)"},
    {"date": "Jan 09", "event": "Los Angeles Film Critics Association Awards Banquet (LAFCA)"},
    {"date": "Jan 09", "event": "BAFTA Tea Party (BAFTA)"},
    {"date": "Jan 09", "event": "Film Independent Spirit Awards Nominees Luncheon (SPIRIT)"},
    {"date": "Jan 09", "event": "Utah Film Critics Association Winners (UFCA)"},
    {"date": "Jan 09", "event": "Greater Western New York Film Critics Association Winners (GWNYFCA)"},
    {"date": "Jan 10", "event": "Hawaii Film Critics Society Winners (HFCS)"},
    {"date": "Jan 10", "event": "Golden Globe Winners (GG) - 8pm ET"},
    {"date": "Jan 11", "event": "Oscar Nomination Voting Begins (AMPAS) – 12pm ET"},
    {"date": "Jan 11", "event": "Cinema Eye Honors Winners (CEH)"},
    {"date": "Jan 11", "event": "Motion Picture Sound Editors Golden Reel Nominations (MPSE)"},
    {"date": "Jan 11", "event": "Online Film Critics Society Nominations (OFCS)"},
    {"date": "Jan 11", "event": "North Carolina Film Critics Association Nominations (NCFCA)"},
    {"date": "Jan 11", "event": "North Dakota Film Society Nominations (NDFS)"},
    {"date": "Jan 12", "event": "Music City Film Critics Association Winners (MCFCA)"},
    {"date": "Jan 12", "event": "American Society of Cinematographers Nominations (ASC)"},
    {"date": "Jan 12", "event": "Cinema Audio Society Nominations (CAS)"},
    {"date": "Jan 12", "event": "National Board of Review Awards Gala (NBR)"},
    {"date": "Jan 12", "event": "Writers Guild of America Winner Voting Begins (WGA)"},
    {"date": "Jan 13", "event": "Actor Award Winner Voting Begins (ACTOR)"},
    {"date": "Jan 14", "event": "Chicago Indie Critics Windie Award Winners (CIC)"},
    {"date": "Jan 14", "event": "American Cinema Editors Eddie Nominations (ACE)"},
    {"date": "Jan 14", "event": "BAFTA Round Two Voting Ends (BAFTA)"},
    {"date": "Jan 15", "event": "Oscar Nomination Voting Ends (AMPAS) – 8pm ET"},
    {"date": "Jan 16", "event": "European Film Award Winners (EFA)"},
    {"date": "Jan 17", "event": "Internacional Cinephile Society Nominations (ICS)"},
    {"date": "Jan 18", "event": "North Dakota Film Society Winners (NDFS)"},
    {"date": "Jan 19", "event": "Dorian Award Winners (GALECA)"},
    {"date": "Jan 19", "event": "BAFTA Nominations (BAFTA)"},
    {"date": "Jan 19", "event": "Visual Effects Society Nominations (VES)"},
    {"date": "Jan 19", "event": "Guild of Music Supervisors Nominations (GMS)"},
    {"date": "Jan 20", "event": "Annie Award Nominations (ANNIE)"},
    {"date": "Jan 21", "event": "Oscar Nominations (AMPAS) - 5:30am ET"},
    {"date": "Jan 22", "event": "Producers Guild of America Winner Voting Begins (PGA)"},
    {"date": "Jan 22", "event": "César Awards Nominations (CESAR)"},
    {"date": "Jan 25", "event": "The Lumière Awards Winners (TLA)"},
    {"date": "Jan 25", "event": "Online Film Critics Society Winners (OFCS)"},
    {"date": "Jan 25", "event": "North Carolina Film Critics Association Winners (NCFCA)"},
    {"date": "Jan 26", "event": "USC Scripter Finalists (USC)"},
    {"date": "Jan 26", "event": "BAFTA Winner Voting Begins (BAFTA)"},
    {"date": "Jan 26", "event": "Writers Guild of America Winner Voting Ends (WGA)"},
    {"date": "Jan 28", "event": "Association of Motion Picture Sound Feature Film Winner (AMPS)"},
    {"date": "Jan 29", "event": "Directors Guild of America Winner Voting Ends (DGA)"},
    {"date": "Jan 30", "event": "Directors Guild of America Winners (DGA)"},
    {"date": "Feb 04", "event": "Society of Composers and Lyricists Winners (SCL)"},
    {"date": "Feb 05", "event": "Australian Academy of Cinema and Television Arts Awards Winners (AACTA)"},
    {"date": "Feb 06", "event": "American Cinema Editors Eddie Winners (ACE)"},
    {"date": "Feb 06", "event": "British Society of Cinematographers Winners (BSC)"},
    {"date": "Feb 06", "event": "Goya Awards (GOYA)"},
    {"date": "Feb 06", "event": "Santa Barbara International Film Festival (SBIFF)"},
    {"date": "Feb 07", "event": "London Film Critics’ Circle Winners (LFCC)"},
    {"date": "Feb 07", "event": "Grammy Awards Ceremony (GRAMMY) - 7pm ET"},
    {"date": "Feb 09", "event": "American Cinematheque Award Tribute to Robert Pattinson (ACA)"},
    {"date": "Feb 13", "event": "Writers Guild of America Winners (WGA)"},
    {"date": "Feb 14", "event": "Satellite Award Winners (IPA)"},
    {"date": "Feb 15", "event": "Black Reel Awards Winners (BRA)"},
    {"date": "Feb 16", "event": "BAFTA Winner Voting Ends (BAFTA)"},
    {"date": "Feb 16", "event": "Oscar Nominees Luncheon (AMPAS)"},
    {"date": "Feb 16", "event": "Casting Society of America Artios Film Nominations (CSA)"},
    {"date": "Feb 17", "event": "Visual Effects Society Winners (VES)"},
    {"date": "Feb 19", "event": "Producers Guild of America Winner Voting Ends (PGA)"},
    {"date": "Feb 20", "event": "Makeup Artists and Hair Stylists Guild Winners (MUAHS)"},
    {"date": "Feb 20", "event": "Annie Award Winners (ANNIE)"},
    {"date": "Feb 20", "event": "USC Scripter Winners (USC)"},
    {"date": "Feb 21", "event": "BAFTA Winners (BAFTA) - 2pm ET"},
    {"date": "Feb 21", "event": "Set Decorators Society of America Winners (SDSA)"},
    {"date": "Feb 21", "event": "Guild of Music Supervisors Winners (GMS)"},
    {"date": "Feb 25", "event": "Costume Designers Guild Winners (CDG)"},
    {"date": "Feb 25", "event": "Oscar Winner Voting Begins (AMPAS) – 12pm ET"},
    {"date": "Feb 25", "event": "César Awards (CESAR)"},
    {"date": "Feb 26", "event": "Actor Award Winner Voting Ends (ACTOR) – 3pm ET"},
    {"date": "Feb 27", "event": "Producers Guild of America Winners (PGA)"},
    {"date": "Feb 27", "event": "Art Directors Guild Winners (ADG)"},
    {"date": "Feb 28", "event": "Actor Award Winners (ACTOR) - 8pm ET"},
    {"date": "Mar 04", "event": "Oscar Winner Voting Ends (AMPAS) – 8pm ET"},
    {"date": "Mar 06", "event": "Cinema Audio Society Winners (CAS)"},
    {"date": "Mar 06", "event": "Independent Spirit Award Winners (SPIRIT) - 5pm ET"},
    {"date": "Mar 07", "event": "American Society of Cinematographers Winners (ASC)"},
    {"date": "Mar 07", "event": "Motion Picture Sound Editors Golden Reel Winners (MPSE)"},
    {"date": "Mar 14", "event": "Oscar Winners (AMPAS) - 7pm ET"}
]

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# Reverse lookup map for IANA names whose %Z returns numeric offsets (e.g., "-03")
IANA_TO_ACRONYM = {
    "America/Sao_Paulo": "BRT",
    "America/Argentina/Buenos_Aires": "ART",
    "Asia/Kolkata": "IST",
}

def format_event(item: dict) -> str:
    """Formats an award item, turning an optional 'url' into a Discord masked hyperlink."""
    text = item["event"]
    url = item.get("url")
    if url:
        label = item.get("link_text", "Watch Here")
        return f"{text} ([{label}]({url}))"
    return text

def get_today_in_tz(tz_input: str) -> tuple[datetime.date, str]:
    """Resolves an alias or IANA timezone string and returns (current_date, display_acronym)."""
    upper_input = tz_input.upper()
    tz_name = TZ_ALIASES.get(upper_input, tz_input)
    tz_info = ZoneInfo(tz_name)
    now = datetime.datetime.now(tz_info)

    # 1. If the user explicitly typed an alias (e.g., "ET", "UK", "BRT"), keep it
    if upper_input in TZ_ALIASES:
        display_tz = upper_input
    # 2. Otherwise, check if it's in our manual fallback map
    elif tz_name in IANA_TO_ACRONYM:
        display_tz = IANA_TO_ACRONYM[tz_name]
    # 3. Otherwise, let Python extract the active acronym (e.g., "EST", "CET", "JST")
    else:
        display_tz = now.strftime("%Z")

    return now.date(), display_tz

def get_event_date(date_str: str, reference_today: datetime.date) -> datetime.date:
    temp_date = datetime.datetime.strptime(date_str, "%b %d")
    year = reference_today.year + 1 if temp_date.month < 11 else reference_today.year
    return datetime.date(year, temp_date.month, temp_date.day)

async def send_chunked(ctx, chunks: list[str], header: str = "", sep: str = "\n", limit: int = 1990):
    """Sends joined chunks in one or more messages while staying under Discord's length limit."""
    message = header
    for chunk in chunks:
        joiner = sep if message != header else ""
        if len(message) + len(joiner) + len(chunk) > limit:
            if message:
                await ctx.send(message)
            message = chunk
        else:
            message += joiner + chunk

    if message:
        await ctx.send(message)

@bot.command(name='today')
async def today_awards(ctx, tz: str = "ET"):
    try:
        today, tz_name = get_today_in_tz(tz)
    except (ZoneInfoNotFoundError, ValueError):
        await ctx.send(
            f"Unknown timezone `{tz}`. Try an abbreviation like `ET`, `PT`, `UK`, `CET`, `BRT`, "
            f"or a full IANA name like `America/New_York` or `Europe/London`."
        )
        return

    events = [format_event(item) for item in awards_data if get_event_date(item['date'], today) == today]

    if events:
        await ctx.send(f"**Awards Today ({today.strftime('%b %d')} — {tz_name}):**\n" + "\n".join(events))
    else:
        await ctx.send(f"No awards scheduled for today ({today.strftime('%b %d')} — {tz_name}).")

@bot.command(name='week')
async def week_awards(ctx, tz: str = "ET"):
    try:
        today, tz_name = get_today_in_tz(tz)
    except (ZoneInfoNotFoundError, ValueError):
        await ctx.send(
            f"Unknown timezone `{tz}`. Try an abbreviation like `ET`, `PT`, `UK`, `CET`, `BRT`, "
            f"or a full IANA name like `America/New_York` or `Europe/London`."
        )
        return

    end_date = today + datetime.timedelta(days=6)
    grouped_events: dict[datetime.date, list[str]] = {}

    for item in awards_data:
        e_date = get_event_date(item['date'], today)
        if today <= e_date <= end_date:
            grouped_events.setdefault(e_date, []).append(format_event(item))

    window_label = f"{today.strftime('%b %d')} – {end_date.strftime('%b %d')} — {tz_name}"
    if not grouped_events:
        await ctx.send(f"No awards scheduled for the next 7 days ({window_label}).")
        return

    blocks = []
    for e_date in sorted(grouped_events):
        today_tag = " (Today)" if e_date == today else ""
        day_header = f"**{e_date.strftime('%a, %b %d')}{today_tag}**"
        day_items = "\n".join(f"• {ev}" for ev in grouped_events[e_date])
        blocks.append(f"{day_header}\n{day_items}")

    await send_chunked(
        ctx,
        blocks,
        header=f"**Awards Next 7 Days ({window_label}):**\n\n",
        sep="\n\n",
    )

@bot.command(name='next')
async def next_awards(ctx, tz: str = "ET"):
    try:
        today, tz_name = get_today_in_tz(tz)
    except (ZoneInfoNotFoundError, ValueError):
        await ctx.send(
            f"Unknown timezone `{tz}`. Try an abbreviation like `ET`, `PT`, `UK`, `CET`, `BRT`, "
            f"or a full IANA name like `America/New_York` or `Europe/London`."
        )
        return

    next_date = None
    events = []

    for item in awards_data:
        e_date = get_event_date(item['date'], today)
        if e_date > today:
            if next_date is None or e_date == next_date:
                next_date = e_date
                events.append(format_event(item))
            elif e_date > next_date:
                break

    if events:
        date_str = next_date.strftime('%b %d')
        await ctx.send(f"**Next Awards ({date_str} — from {tz_name}):**\n" + "\n".join(events))
    else:
        await ctx.send("No upcoming awards found.")

@bot.command(name='search')
async def search_awards(ctx, *acronyms: str):
    cleaned = []
    seen_acronyms = set()
    for raw in acronyms:
        for part in raw.split(","):
            code = part.strip().upper()
            if code and code not in seen_acronyms:
                seen_acronyms.add(code)
                cleaned.append(code)

    if not cleaned:
        await ctx.send("Please provide at least one acronym, e.g. `!search GG CCA` or `!search AMPAS`.")
        return

    targets = {f"({code})" for code in cleaned}
    results = []
    for item in awards_data:
        if any(tag in item['event'] for tag in targets):
            results.append(f"**{item['date']}**: {format_event(item)}")

    query_label = ", ".join(cleaned)
    if not results:
        await ctx.send(f"No awards found for: {query_label}")
        return

    await send_chunked(
        ctx,
        results,
        header=f"**Search Results for {query_label}:**\n",
        sep="\n",
    )

async def main():
    await start_server()
    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        raise ValueError("DISCORD_TOKEN environment variable not set")

    delay = 60
    while True:
        try:
            print("Connecting to Discord...", flush=True)
            await bot.start(token)
        except discord.HTTPException as e:
            if e.status == 429:
                print(f"Rate limited by Discord (429). Retrying in {delay}s...", flush=True)
                await bot.close()
                await asyncio.sleep(delay)
                delay = min(delay * 2, 900)
            else:
                raise

if __name__ == "__main__":
    asyncio.run(main())
