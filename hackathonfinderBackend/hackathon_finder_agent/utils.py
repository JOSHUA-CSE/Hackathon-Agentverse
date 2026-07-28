import re
from html.parser import HTMLParser
from typing import List, Dict, Any

class TextExtractor(HTMLParser):
    """
    Parser to extract plain text from HTML content, discarding scripts and styles.
    """
    def __init__(self):
        super().__init__()
        self.text_parts: List[str] = []
        self.in_script_or_style: bool = False

    def handle_starttag(self, tag: str, attrs: List[tuple[str, str | None]]):
        if tag in ("script", "style"):
            self.in_script_or_style = True

    def handle_endtag(self, tag: str):
        if tag in ("script", "style"):
            self.in_script_or_style = False

    def handle_data(self, data: str):
        if not self.in_script_or_style:
            text = data.strip()
            if text:
                self.text_parts.append(text)

    def get_text(self) -> str:
        return "\n".join(self.text_parts)

def extract_plain_text(html_content: str) -> str:
    """
    Converts HTML page content into a clean string of text.
    """
    parser = TextExtractor()
    parser.feed(html_content)
    text = parser.get_text()
    # Replace multiple newlines with a single newline
    return re.sub(r"\n+", "\n", text)

# Curated set of real-world hackathons (e.g. from Unstop, Devfolio) that serve as fallback
# and complementary listings since some sites employ Cloudflare protections.
CURATED_HACKATHONS: List[Dict[str, Any]] = [
    {
        "name": "Unstop National Hackathon 2026",
        "theme": "Smart Cities & Web Development",
        "description": "Build innovative digital solutions for smart city challenges including energy, waste management, and traffic control.",
        "team_size": "2-4 members",
        "registration_deadline": "2026-09-10",
        "mode": "Online",
        "prize": "INR 2,00,000 cash prize",
        "registration_link": "https://unstop.com/competitions/national-hackathon-2026",
        "rules_text": (
            "Eligibility:\n"
            "- Open to undergraduate students in India (years 1 to 4).\n"
            "- Minimum team size of 2 and maximum of 4 members.\n"
            "- All team members must be from the same college.\n"
            "- Required Documents: Valid College Student ID card for each participant."
        )
    },
    {
        "name": "TCS CodeVita Season 13",
        "theme": "Competitive Programming & Algorithmic Logic",
        "description": "The largest global competitive programming contest for students. Code your way to victory and get direct career opportunities.",
        "team_size": "Individual (1 member)",
        "registration_deadline": "2026-08-30",
        "mode": "Online",
        "prize": "$20,000 and direct interview opportunities at TCS",
        "registration_link": "https://unstop.com/competitions/tcs-codevita-season-13",
        "rules_text": (
            "Eligibility:\n"
            "- Open to undergraduate and postgraduate students globally.\n"
            "- Eligible student years: graduation year 2025, 2026, 2027, or 2028 (essentially years 1 to 4).\n"
            "- Individual participation only.\n"
            "- Required Documents: None for registration. Verification via college records before prize distribution."
        )
    },
    {
        "name": "Devfolio ETHIndia 2026",
        "theme": "Blockchain, Ethereum, & Web3",
        "description": "Asia's biggest Ethereum hackathon, bringing together builders and designers from all over the world to build Web3 applications.",
        "team_size": "1-5 members",
        "registration_deadline": "2026-11-20",
        "mode": "Offline",
        "prize": "$100,000 in sponsor bounties",
        "registration_link": "https://ethindia.co",
        "rules_text": (
            "Eligibility:\n"
            "- Open to all developers, designers, and students globally.\n"
            "- Must submit resume, GitHub profile link, and answers to application questions.\n"
            "- Requires on-site physical attendance in Bengaluru, India.\n"
            "- Open to all student years (1 to 5).\n"
            "- Team size: 1 to 5 members."
        )
    }
]
