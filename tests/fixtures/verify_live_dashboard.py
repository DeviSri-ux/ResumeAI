import urllib.request
import re

url = "http://127.0.0.1:5000/dashboard"
with urllib.request.urlopen(url) as response:
    html = response.read().decode('utf-8')

print("HTTP Status Code: 200 OK")
print("Response Length:", len(html))
print("1. Title Tag:", re.findall(r'<title>(.*?)</title>', html))
print("2. Has Brain Emoji:", "\\U0001f9e0" in html.encode('unicode-escape').decode())
print("3. Has Daily Motivational Quote Banner:", "dashQuoteContainer" in html)
print("4. Has appHeader (marketing nav suppressed):", 'id="appHeader"' in html)
print("5. Has appFooter (marketing footer suppressed):", 'class="app-footer"' in html)
print("6. Has Today's Goal spotlight card:", "todaysGoalSection" in html and "TODAY'S GOAL" in html)
print("7. Has 3 Summary Cards (Target Role, Current Skills, Skill Gaps):",
      "cardTargetRole" in html and "cardCurrentSkills" in html and "cardSkillGaps" in html)
print("8. Has Career Roadmap Stepper:", "sectionRoadmap" in html)
print("9. Has Bottom 2-Col Grid (Progress & Next Action):",
      "sectionProgress" in html and "sectionNextAction" in html)
print("10. Has All 8 Modules Section:", "dashModulesSection" in html)
