from django.core.management.base import BaseCommand
from transconnectky_api.models import Resource
from django.contrib.auth import get_user_model
from django.utils.dateparse import parse_datetime

class Command(BaseCommand):
    help = 'Seeds resources and handles taggit tags automatically'

    def handle(self, *args, **kwargs):

        User = get_user_model()
        # Your raw data (abbreviated for example)
        data = [
  {
    "id": 4,
    "user": "pmaxwell",
    "name": "Fairness Campaign",
    "type": "Advocacy Group",
    "url": "https://www.fairness.org/",
    "pub_date": "2025-09-22T12:48:28.304328-05:00",
    "public": True,
    "description": "Kentucky’s statewide LGBTQ advocacy organization founded in 1991; it works through legislative advocacy and public education to achieve comprehensive civil‑rights legislation protecting people from discrimination based on sexual orientation and gender identity and to advance fairness across Kentucky【806182307411126†L80-L87】.",
    "provider": "Fairness Campaign",
    "tags": [
      "Advocacy",
      "Education"
    ]
  },
  {
    "id": 5,
    "user": "pmaxwell",
    "name": "Kentucky Health Justice Network (KHJN)",
    "type": "Advocacy Group",
    "url": "https://www.kentuckyhealthjusticenetwork.org/",
    "pub_date": "2025-09-22T12:48:28.407005-05:00",
    "public": True,
    "description": "KHJN uses a reproductive‑justice framework to build the power of Kentuckians through direct support, education and outreach, advocating for reproductive freedom and trans health equity across the state【384425182690134†L60-L69】.",
    "provider": "Kentucky Health Justice Network",
    "tags": [
      "Advocacy",
      "Education",
      "Financial Assistance",
      "Healthcare"
    ]
  },
  {
    "id": 6,
    "user": "pmaxwell",
    "name": "TransKentucky",
    "type": "Facebook Group",
    "url": "https://www.transkentucky.com/",
    "pub_date": "2025-09-22T12:48:28.514081-05:00",
    "public": True,
    "description": "A support, social and resource group serving Lexington and Kentucky that offers a safe place where transgender individuals and people who do not fit standard gender norms can express their true selves and connect with community resources【623565047364457†L20-L31】.",
    "provider": "TransKentucky",
    "tags": [
      "Peer Support",
      "Social Support"
    ]
  },
  {
    "id": 7,
    "user": "pmaxwell",
    "name": "Louisville Youth Group (LYG)",
    "type": "Youth Services",
    "url": "https://www.louisvilleyouthgroup.org/",
    "pub_date": "2025-09-22T12:48:28.622297-05:00",
    "public": True,
    "description": "A nonprofit organization that empowers QTBIPoC/LGBTQIA+ youth in Louisville to become healthy and resilient leaders through community connection, life‑skills education and social advocacy【798354504111523†L63-L69】.",
    "provider": "Louisville Youth Group Inc.",
    "tags": [
      "Advocacy",
      "Education",
      "Families",
      "Peer Support",
      "Social Support",
      "Youth"
    ]
  },
  {
    "id": 8,
    "user": "pmaxwell",
    "name": "University of Louisville Transgender Care (UofL Medicine)",
    "type": "Medical Clinic",
    "url": "https://louisville.edu/medicine/departments/familymedicine/clinical/transgender-care",
    "pub_date": "2025-09-22T12:48:28.717766-05:00",
    "public": True,
    "description": "Provides gender‑affirming healthcare at the UofL School of Medicine; the clinic offers support, education and management of hormone therapy for transgender, gender‑nonbinary and gender‑diverse individuals using evidence‑based guidelines【248043110589599†L308-L318】.",
    "provider": "University of Louisville School of Medicine",
    "tags": [
      "Education",
      "Healthcare"
    ]
  },
  {
    "id": 9,
    "user": "pmaxwell",
    "name": "Transform Health Services (University of Kentucky)",
    "type": "Medical Clinic",
    "url": "https://ukhealthcare.uky.edu/transform-health",
    "pub_date": "2025-09-22T12:48:28.817422-05:00",
    "public": True,
    "description": "An interprofessional healthcare home for LGBTQ+ patients in Kentucky; its mission is to improve LGBTQ+ health by providing evidence‑based, high‑quality care, training healthcare providers, conducting research and offering outreach and resources【923298153097426†L398-L410】.",
    "provider": "University of Kentucky HealthCare",
    "tags": [
      "Education",
      "Healthcare",
      "Social Support"
    ]
  },
  {
    "id": 10,
    "user": "pmaxwell",
    "name": "AVOL Kentucky",
    "type": "Medical Clinic",
    "url": "https://avolky.org/",
    "pub_date": "2025-09-22T12:48:28.918547-05:00",
    "public": True,
    "description": "A community organization whose mission is to collaborate with communities across Kentucky to end the stigma around HIV and other chronic health conditions; it offers free HIV testing, STI screening, treatment and reliable health information【656038004020611†L62-L73】.",
    "provider": "AVOL Kentucky",
    "tags": [
      "Community Support",
      "HIV/AIDS",
      "Health"
    ]
  },
  {
    "id": 11,
    "user": "pmaxwell",
    "name": "Lexington Pride Center (formerly Pride Community Services Organization)",
    "type": "Community Center",
    "url": "https://www.lexpridecenter.org/",
    "pub_date": "2025-09-22T12:48:29.022013-05:00",
    "public": True,
    "description": "Community center and Pride Festival and works to create safe and inclusive spaces, programming and services that celebrate and empower the intersectional lives of LGBTQIA+ Kentuckians【78111698431344†L190-L205】.",
    "provider": "Lexington Pride Center",
    "tags": [
      "Peer Support",
      "Social Support"
    ]
  },
  {
    "id": 12,
    "user": "pmaxwell",
    "name": "PFLAG Louisville",
    "type": "Community Center",
    "url": "https://pflaglouisville.org/",
    "pub_date": "2025-09-22T12:48:29.125258-05:00",
    "public": True,
    "description": "Local chapter of PFLAG; its mission is to create a caring, just and affirming world for LGBTQ+ people and those who love them, offering support meetings and resources for families and allies【110082829366799†L44-L55】.",
    "provider": "PFLAG Louisville",
    "tags": [
      "Community Support",
      "Families",
      "Peer Support",
      "Youth"
    ]
  },
  {
    "id": 13,
    "user": "pmaxwell",
    "name": "The Trevor Project",
    "type": "Hotline",
    "url": "https://www.thetrevorproject.org/",
    "pub_date": "2025-09-22T12:48:29.226297-05:00",
    "public": True,
    "description": "A national organization whose mission is to end suicide among LGBTQ young people; it provides crisis intervention and suicide‑prevention services, including a 24/7 hotline, chat and text support for LGBTQ youth under 25【334015377672374†L309-L338】.",
    "provider": "The Trevor Project",
    "tags": [
      "Crisis Support",
      "Youth"
    ]
  },
  {
    "id": 14,
    "user": "pmaxwell",
    "name": "Trans Lifeline",
    "type": "Hotline",
    "url": "https://translifeline.org/",
    "pub_date": "2025-09-22T12:48:29.329058-05:00",
    "public": True,
    "description": "A grassroots hotline and micro‑grant organization run by and for trans people; it connects transgender callers to peer support and the resources they need to survive and thrive【446548596283463†L90-L103】.",
    "provider": "Trans Lifeline",
    "tags": [
      "Crisis Support",
      "Financial Assistance"
    ]
  },
  {
    "id": 15,
    "user": "pmaxwell",
    "name": "Advocates for Trans Equality (formerly NCTE/TLDEF)",
    "type": "Advocacy Group",
    "url": "https://transequality.org/",
    "pub_date": "2025-09-22T12:48:29.429151-05:00",
    "public": True,
    "description": "Formed by the merger of the National Center for Transgender Equality and the Transgender Legal Defense & Education Fund; the organization works to shift government and society toward a future where trans people can live joyfully and without barriers【566226321126743†L146-L154】.",
    "provider": "Advocates for Trans Equality",
    "tags": [
      "Advocacy"
    ]
  },
  {
    "id": 16,
    "user": "pmaxwell",
    "name": "Human Rights Campaign (HRC)",
    "type": "Advocacy Group",
    "url": "https://www.hrc.org/",
    "pub_date": "2025-09-22T12:48:29.531988-05:00",
    "public": True,
    "description": "The largest LGBTQ civil‑rights organization in the U.S.; HRC and its Foundation fight to make equality, equity and liberation a reality for LGBTQ+ people by mobilizing voters, changing hearts and minds through programming and advancing inclusive policies in institutions and systems【750242324217852†L52-L70】.",
    "provider": "Human Rights Campaign",
    "tags": [
      "Advocacy",
      "Education",
      "Legal"
    ]
  },
  {
    "id": 17,
    "user": "pmaxwell",
    "name": "Lambda Legal",
    "type": "Legal Aid",
    "url": "https://www.lambdalegal.org/",
    "pub_date": "2025-09-22T12:48:29.633639-05:00",
    "public": True,
    "description": "A national organization committed to achieving full recognition of the civil rights of lesbian, gay, bisexual, transgender people and those living with HIV through impact litigation, education and public policy work【974372389660721†L100-L103】.",
    "provider": "Lambda Legal",
    "tags": [
      "Advocacy",
      "Education",
      "HIV/AIDS",
      "Legal"
    ]
  },
  {
    "id": 18,
    "user": "pmaxwell",
    "name": "National LGBTQ Task Force",
    "type": "Advocacy Group",
    "url": "https://www.thetaskforce.org/",
    "pub_date": "2025-09-22T12:48:29.737465-05:00",
    "public": True,
    "description": "Dedicated to achieving freedom and justice for LGBTQ people and their families; the Task Force advances this mission through proactive, targeted initiatives that change laws and expand opportunities nationwide【432926405595753†L92-L100】.",
    "provider": "National LGBTQ Task Force",
    "tags": [
      "Advocacy",
      "Education"
    ]
  },
  {
    "id": 19,
    "user": "pmaxwell",
    "name": "GLSEN (Gay, Lesbian & Straight Education Network)",
    "type": "Advocacy Group",
    "url": "https://www.glsen.org/",
    "pub_date": "2025-09-22T12:48:29.838730-05:00",
    "public": True,
    "description": "National organization working to ensure that each member of every school community is valued and respected regardless of sexual orientation or gender identity/expression; GLSEN develops school climates where differences are celebrated and welcomes members committed to creating safe, inclusive K‑12 environments【639956332297952†L92-L100】.",
    "provider": "GLSEN",
    "tags": [
      "Advocacy",
      "Education"
    ]
  },
  {
    "id": 20,
    "user": "pmaxwell",
    "name": "GLAAD (Gay & Lesbian Alliance Against Defamation)",
    "type": "Advocacy Group",
    "url": "https://glaad.org/",
    "pub_date": "2025-09-22T12:48:29.942547-05:00",
    "public": True,
    "description": "A leading nonprofit dedicated to LGBTQ+ advocacy and cultural transformation; its mission is to ensure fair, accurate and inclusive representation across media platforms and to create national and local programs that advance LGBTQ acceptance worldwide【741745479926616†L114-L118】.",
    "provider": "GLAAD",
    "tags": [
      "Advocacy",
      "Education"
    ]
  },
  {
    "id": 21,
    "user": "pmaxwell",
    "name": "Mandala House",
    "type": "Mental Health",
    "url": "https://www.mandalalouisville.com/",
    "pub_date": "2025-09-22T12:48:30.045046-05:00",
    "public": True,
    "description": "Gender-affirming counseling provider in Louisville offering mental health services and educational events for trans and nonbinary individuals【505329013400766†L160-L165】.",
    "provider": "Mandala House",
    "tags": [
      "social-support",
      "Education",
      "Mental Health",
      "Peer Support",
      "Support Group"
    ]
  },
  {
    "id": 22,
    "user": "pmaxwell",
    "name": "Nightingale Healthcare",
    "type": "Medical Clinic",
    "url": "https://nghealthcareberea.com/",
    "pub_date": "2025-09-22T12:48:30.147215-05:00",
    "public": True,
    "description": "Berea-based clinic providing psychological assessment, psychiatric care, hormone therapy management and STI screening for transgender patients【505329013400766†L90-L94】.",
    "provider": "Nightingale Healthcare",
    "tags": [
      "Healthcare",
      "Mental Health"
    ]
  },
  {
    "id": 23,
    "user": "pmaxwell",
    "name": "Folx Health",
    "type": "Medical Clinic",
    "url": "https://www.folxhealth.com/",
    "pub_date": "2025-09-22T12:48:30.249369-05:00",
    "public": True,
    "description": "Telehealth-only service providing gender-affirming care and hormone therapy with self-pay membership options for Kentucky residents【505329013400766†L190-L193】.",
    "provider": "Folx Health",
    "tags": [
      "Healthcare",
      "Telehealth"
    ]
  },
  {
    "id": 24,
    "user": "pmaxwell",
    "name": "Plume",
    "type": "Medical Clinic",
    "url": "https://getplume.co/map/gender-affirming-hormone-therapy-in-kentucky/",
    "pub_date": "2025-09-22T12:48:30.350303-05:00",
    "public": True,
    "description": "Telehealth provider offering gender-affirming hormone therapy via a monthly membership, accessible to patients in Kentucky【505329013400766†L194-L199】.",
    "provider": "Plume",
    "tags": [
      "Healthcare",
      "Telehealth"
    ]
  },
  {
    "id": 25,
    "user": "pmaxwell",
    "name": "Trans Clinique",
    "type": "Medical Clinic",
    "url": "https://transclinique.com/",
    "pub_date": "2025-09-22T12:48:30.475896-05:00",
    "public": True,
    "description": "Telehealth platform that offers gender-affirming care through monthly memberships with insurance and no-insurance options【505329013400766†L201-L204】.",
    "provider": "Trans Clinique",
    "tags": [
      "Healthcare",
      "Telehealth"
    ]
  },
  {
    "id": 26,
    "user": "pmaxwell",
    "name": "True U Clinic",
    "type": "Medical Clinic",
    "url": "https://trueuclinic.com/kentucky/",
    "pub_date": "2025-09-22T12:48:30.613297-05:00",
    "public": True,
    "description": "Telehealth clinic providing self-pay gender-affirming care in Kentucky; insurance is not accepted【505329013400766†L211-L214】.",
    "provider": "True U Clinic",
    "tags": [
      "Telehealth",
      "Healthcare"
    ]
  },
  {
    "id": 27,
    "user": "pmaxwell",
    "name": "Empower Pharmacy",
    "type": "Medical Clinic",
    "url": "https://www.empowerpharmacy.com/compound-medication/gender-affirming-care/",
    "pub_date": "2025-09-22T12:48:30.723567-05:00",
    "public": True,
    "description": "Compounding pharmacy that ships anywhere in Kentucky and offers gender-affirming medications, sexual wellness products and other compounded medicines【505329013400766†L216-L219】.",
    "provider": "Empower Pharmacy",
    "tags": [
      "Pharmacy"
    ]
  },
  {
    "id": 28,
    "user": "pmaxwell",
    "name": "New Era Pharmacy",
    "type": "Medical Clinic",
    "url": "https://newerapharmacy.com/",
    "pub_date": "2025-09-22T12:48:30.830782-05:00",
    "public": True,
    "description": "Compounding pharmacy that ships medications to patients; offers gender-affirming care, specialty fertility medications and other services【505329013400766†L221-L224】.",
    "provider": "New Era Pharmacy",
    "tags": [
      "Pharmacy"
    ]
  },
  {
    "id": 29,
    "user": "pmaxwell",
    "name": "JustFund Kentucky",
    "type": "Nonprofit Organization",
    "url": "https://justfundky.org/",
    "pub_date": "2025-09-22T12:48:30.936256-05:00",
    "public": True,
    "description": "Statewide nonprofit that provides grants and supports LGBTQ+ events and programs across Kentucky【505329013400766†L268-L269】.",
    "provider": "JustFund Kentucky",
    "tags": [
      "Endowment"
    ]
  },
  {
    "id": 30,
    "user": "pmaxwell",
    "name": "EKY Mutual Aid",
    "type": "Community Center",
    "url": "https://www.patreon.com/ekymutualaid",
    "pub_date": "2025-09-22T12:48:31.036019-05:00",
    "public": True,
    "description": "Mutual aid network in Eastern Kentucky that provides support and assistance to marginalized community members【505329013400766†L271-L273】.",
    "provider": "EKY Mutual Aid",
    "tags": [
      "Mentla Health",
      "Peer Support",
      "Social Support"
    ]
  },
  {
    "id": 31,
    "user": "pmaxwell",
    "name": "Kentuckiana AIDS Alliance",
    "type": "Community Center",
    "url": "https://www.kentuckianaaidsalliance.org/",
    "pub_date": "2025-09-22T12:48:31.139129-05:00",
    "public": True,
    "description": "Alliance that connects HIV/AIDS nonprofits in the Kentuckiana region to coordinate support and resources for people living with HIV【505329013400766†L276-L279】.",
    "provider": "Kentuckiana AIDS Alliance",
    "tags": [
      "HIV/AIDS"
    ]
  },
  {
    "id": 32,
    "user": "pmaxwell",
    "name": "LivWell Community Health Service",
    "type": "Medical Clinic",
    "url": "https://livwellchs.org/",
    "pub_date": "2025-09-22T12:48:31.240555-05:00",
    "public": True,
    "description": "Paducah-based health service providing HIV prevention, medical care, case management, mental health, housing and nutrition resources【505329013400766†L280-L285】.",
    "provider": "LivWell Community Health Service",
    "tags": [
      "HIV/AIDS",
      "Housing",
      "Mental Health",
      "Nutrition"
    ]
  },
  {
    "id": 33,
    "user": "pmaxwell",
    "name": "Alford Law Office",
    "type": "Legal Aid",
    "url": "https://www.alfordlawoffice.com/abbie",
    "pub_date": "2025-09-22T12:48:31.340475-05:00",
    "public": True,
    "description": "Law office offering legal name change support for transgender individuals in Kentucky【505329013400766†L304-L307】.",
    "provider": "Alford Law Office",
    "tags": [
      "Legal"
    ]
  },
  {
    "id": 34,
    "user": "pmaxwell",
    "name": "Kentucky Youth Law Project",
    "type": "Legal Aid",
    "url": "https://www.kylp.org/",
    "pub_date": "2025-09-22T12:48:31.441884-05:00",
    "public": True,
    "description": "Non-profit law firm that provides legal representation and advocacy for LGBTQ youth in Kentucky【505329013400766†L309-L311】.",
    "provider": "Kentucky Youth Law Project",
    "tags": [
      "Advocacy",
      "Legal",
      "Youth"
    ]
  },
  {
    "id": 35,
    "user": "pmaxwell",
    "name": "Sweet Evening Breeze",
    "type": "Youth Services",
    "url": "https://sweeteveningbreeze.org/",
    "pub_date": "2025-09-22T12:48:31.547530-05:00",
    "public": True,
    "description": "Louisville-based organization providing shelter and resource connections for unhoused LGBTQ+ young adults【505329013400766†L379-L382】.",
    "provider": "Sweet Evening Breeze",
    "tags": [
      "Clothing Closet",
      "Housing",
      "Social Support"
    ]
  },
  {
    "id": 132,
    "user": "pmaxwell",
    "name": "HRT Out-of-Pocket Medication Cost Guide",
    "type": "guide",
    "url": "notblank",
    "pub_date": "2025-12-10T13:43:29.287817-05:00",
    "public": False,
    "description": "Guide to out-of-pocket HRT medication costs, including GoodRx, lower-cost online pharmacies, and 340B pharmacies.",
    "provider": "Kentucky Health Justice Network (KHJN)",
    "tags": []
  }
]

        # Get or create our primary user
        user, _ = User.objects.get_or_create(username="pmaxwell", defaults={"is_staff": True})

        for item in data:
            resource, created = Resource.objects.update_or_create(
                pk=item['id'],
                defaults={
                    "user": user,
                    "name": item['name'],
                    "type": item['type'],
                    "url": item['url'],
                    "pub_date": parse_datetime(item['pub_date']),
                    "public": item['public'],
                    "description": item['description'],
                    "provider": item['provider'],
                }
            )
            
            # This is the magic part: Taggit handles strings perfectly here
            if item['tags']:
                resource.tags.set(item['tags'])
            
            status = "Created" if created else "Updated"
            self.stdout.write(f"{status} resource: {resource.name}")

        self.stdout.write(self.style.SUCCESS('Successfully seeded all resources!'))