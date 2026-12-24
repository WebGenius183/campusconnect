from django.core.management.base import BaseCommand
from accounts.models import University

UNIVERSITIES = [
    # =========================
    # UNIVERSITIES
    # =========================

    ("University of Ilorin", "UNILORIN", "Kwara"),
    ("University of Lagos", "UNILAG", "Lagos"),
    ("University of Ibadan", "UI", "Oyo"),
    ("Obafemi Awolowo University", "OAU", "Osun"),
    ("Ahmadu Bello University", "ABU", "Kaduna"),
    ("University of Nigeria, Nsukka", "UNN", "Enugu"),
    ("Lagos State University", "LASU", "Lagos"),
    ("University of Benin", "UNIBEN", "Edo"),
    ("Federal University of Technology, Akure", "FUTA", "Ondo"),
    ("Covenant University", "CU", "Ogun"),
    ("Babcock University", "BU", "Ogun"),
    ("University of Port Harcourt", "UNIPORT", "Rivers"),
    ("Federal University of Agriculture, Abeokuta", "FUNAAB", "Ogun"),
    ("Olabisi Onabanjo University", "OOU", "Ogun"),
    ("University of Jos", "UNIJOS", "Plateau"),
    ("University of Calabar", "UNICAL", "Cross River"),
    ("University of Abuja", "UNIABUJA", "FCT"),
    ("Nnamdi Azikiwe University", "UNIZIK", "Anambra"),
    ("Ladoke Akintola University of Technology", "LAUTECH", "Oyo"),
    ("Kwara State University", "KWASU", "Kwara"),
    ("Ekiti State University", "EKSU", "Ekiti"),
    ("Delta State University", "DELSU", "Delta"),
    ("Rivers State University", "RSU", "Rivers"),
    ("Nasarawa State University", "NSUK", "Nasarawa"),
    ("Benue State University", "BSU", "Benue"),
    ("Osun State University", "UNIOSUN", "Osun"),
    ("Redeemer's University", "RUN", "Osun"),
    ("Landmark University", "LMU", "Kwara"),
    ("Al-Hikmah University", "AHA", "Kwara"),
    ("Summit University", "SUMMIT", "Kwara"),
    ("Thomas Adewumi University", "TAU", "Kwara"),
    ("Kwara State University of Education", "KWASUED", "Kwara"),

    # =========================
    # POLYTECHNICS
    # =========================

    ("Yaba College of Technology", "YABATECH", "Lagos"),
    ("Federal Polytechnic, Ilaro", "FEDPOLYILARO", "Ogun"),
    ("Federal Polytechnic, Ado-Ekiti", "FEDPOLYADO", "Ekiti"),
    ("Federal Polytechnic, Bida", "FEDPOLYBIDA", "Niger"),
    ("Federal Polytechnic, Ede", "FEDPOLYEDE", "Osun"),
    ("Federal Polytechnic, Nekede", "FEDPOLYNEKEDE", "Imo"),
    ("Federal Polytechnic, Offa", "FEDPOLYOFFA", "Kwara"),
    ("Federal Polytechnic, Bauchi", "FEDPOLYBAUCHI", "Bauchi"),
    ("Federal Polytechnic, Oko", "FEDPOLYOKO", "Anambra"),
    ("Federal Polytechnic, Mubi", "FEDPOLYMUBI", "Adamawa"),
    ("Federal Polytechnic, Nasarawa", "FEDPOLYNAS", "Nasarawa"),
    ("Federal Polytechnic, Kaura Namoda", "FEDPOLYKN", "Zamfara"),
    ("Federal Polytechnic, Damaturu", "FEDPOLYDAM", "Yobe"),
    ("Federal Polytechnic, Ukana", "FEDPOLYUKANA", "Akwa Ibom"),
    ("Federal Polytechnic, Kaltungo", "FEDPOLYKAL", "Gombe"),
    ("Federal Polytechnic, Ayede", "FEDPOLYAYEDE", "Oyo"),
    ("Federal Polytechnic, Ohodo", "FEDPOLYOHODO", "Enugu"),
    ("Kwara State Polytechnic", "KWARAPOLY", "Kwara"),
    ("Lagos State Polytechnic", "LASPOTECH", "Lagos"),
    ("Moshood Abiola Polytechnic", "MAPOLY", "Ogun"),
    ("Gateway ICT Polytechnic", "GATEWAYPOLY", "Ogun"),
    ("The Polytechnic, Ibadan", "POLYIBADAN", "Oyo"),
    ("Rufus Giwa Polytechnic", "RUGIPO", "Ondo"),
    ("Osun State Polytechnic", "OSPOLY", "Osun"),
    ("Osun State College of Technology", "OSCOTECH", "Osun"),
    ("Ogun State Institute of Technology", "OGITECH", "Ogun"),
    ("Abia State Polytechnic", "ABIAPOLY", "Abia"),
    ("Akwa Ibom State Polytechnic", "AKWAPOLY", "Akwa Ibom"),
    ("Adamawa State Polytechnic", "ADAMAWAPOLY", "Adamawa"),
    ("Benue State Polytechnic", "BENPOLY", "Benue"),
    ("Kogi State Polytechnic", "KOGIPOLY", "Kogi"),
    ("Nasarawa State Polytechnic", "NASPOLY", "Nasarawa"),
    ("Niger State Polytechnic", "NIGERPOLY", "Niger"),
    ("Delta State Polytechnic, Otefe-Oghara", "DESPO", "Delta"),
    ("Delta State Polytechnic, Ogwashi-Uku", "DESPOGU", "Delta"),
    ("Delta State Polytechnic, Ozoro", "DESPOZ", "Delta"),
    ("Kenule Beeson Saro-Wiwa Polytechnic", "KENPOLY", "Rivers"),
    ("Kaduna Polytechnic", "KADPOLY", "Kaduna"),
    ("Kano State Polytechnic", "KANOPOLY", "Kano"),
    ("Ramat Polytechnic", "RAMATPOLY", "Borno"),
    ("Hussaini Adamu Federal Polytechnic", "HAFEDPOLY", "Jigawa"),
    ("Akanu Ibiam Federal Polytechnic", "AKANUPOLY", "Ebonyi"),
    ("Auchi Polytechnic", "AUCHIPOLY", "Edo"),
    ("Federal Polytechnic, Ado-Ekiti", "FEDPOLYADO", "Ekiti"),
    ("Lens Polytechnic", "LENSPOLY", "Kwara"),
    ("Lagos City Polytechnic", "LAGOSCITYPOLY", "Lagos"),
    ("Crown Polytechnic", "CROWNPOLY", "Edo"),
    ("Graceland Polytechnic", "GRACELANDPOLY", "Rivers"),
    ("Waziri Umaru Federal Polytechnic", "WUFEDPOLY", "Kebbi"),

    # =========================
    # COLLEGES OF EDUCATION
    # =========================

    ("Federal College of Education, Zaria", "FCEZARIA", "Kaduna"),
    ("Federal College of Education, Kano", "FCEKANO", "Kano"),
    ("Federal College of Education, Abeokuta", "FCEABEOKUTA", "Ogun"),
    ("Federal College of Education, Okene", "FCEOKENE", "Kogi"),
    ("Federal College of Education, Pankshin", "FCEPANKSHIN", "Plateau"),
    ("Federal College of Education, Obudu", "FCEOBUDU", "Cross River"),
    ("Federal College of Education, Kontagora", "FCEKONTAGORA", "Niger"),
    ("Federal College of Education, Eha-Amufu", "FCEEHAAMUFU", "Enugu"),
    ("Federal College of Education, Yola", "FCEYOLA", "Adamawa"),
    ("Federal College of Education, Asaba", "FCEASABA", "Delta"),
    ("Federal College of Education, Umunze", "FCEUMUNZE", "Anambra"),
    ("Federal College of Education, Oyo", "FCEOYO", "Oyo"),
    ("Federal College of Education, Iwo", "FCEIWO", "Osun"),
    ("Federal College of Education, Katsina", "FCEKATSINA", "Katsina"),
    ("Federal College of Education, Gombe", "FCEGOMBE", "Gombe"),
    ("Federal College of Education, Bichi", "FCEBICHI", "Kano"),
    ("Federal College of Education, Technical, Akoka", "FCETAKOKA", "Lagos"),
    ("Federal College of Education, Technical, Umunze", "FCETUMUNZE", "Anambra"),
    ("Adeyemi Federal University of Education", "AFUED", "Ondo"),
    ("Tai Solarin Federal University of Education", "TASUED", "Ogun"),
    ("Alvan Ikoku Federal University of Education", "AIFUE", "Imo"),
    ("Lagos State University of Education", "LASUED", "Lagos"),
    ("Kwara State College of Education, Ilorin", "KWCOED", "Kwara"),
    ("Kwara State College of Education, Oro", "COEDORO", "Kwara"),
    ("Emmanuel Alayande University of Education", "EAUED", "Oyo"),
    ("Adeyemi College of Education", "ACEONDO", "Ondo"),
    ("College of Education, Warri", "COEWARRI", "Delta"),
    ("College of Education, Agbor", "COEAGBOR", "Delta"),
    ("College of Education, Ekiadolor", "COEEKIADOLOR", "Edo"),
    ("College of Education, Ikere-Ekiti", "COEIKERE", "Ekiti"),
    ("College of Education, Ilesa", "COEILESA", "Osun"),
    ("Osun State College of Education, Ila-Orangun", "OSCOED", "Osun"),
    ("Ogun State College of Education, Ijebu-Ode", "OSCOEDIJEBU", "Ogun"),
    ("Aminu Saleh College of Education, Azare", "ASCOEA", "Bauchi"),
    ("Adamu Augie College of Education, Argungu", "AACOEA", "Kebbi"),
    ("Shehu Shagari College of Education, Sokoto", "SSCOES", "Sokoto"),
    ("Isa Kaita College of Education, Dutsin-Ma", "IKCOED", "Katsina"),
    ("Jigawa State College of Education, Gumel", "JSCOEG", "Jigawa"),
    ("Sa'adatu Rimi College of Education", "SRCOE", "Kano"),
    ("FCT College of Education, Zuba", "FCTCOE", "FCT"),
    ("Federal College of Education, Katsina-Ala", "FCEKATSINAALA", "Benue"),
    ("Ansar-Ud-Deen College of Education, Isolo", "ADCOE", "Lagos"),
    ("Adeniran Ogunsanya College of Education", "AOCOED", "Lagos"),
    ("St. Augustine College of Education", "SACOED", "Lagos"),
    ("African Thinkers Community of Inquiry College of Education", "ATCOICOE", "Enugu"),
    ("Adesina College of Education", "ADCOESHARE", "Kwara"),
]


class Command(BaseCommand):
    help = "Load Nigerian tertiary institutions"

    def handle(self, *args, **options):
        created_count = 0

        for name, short_name, state in UNIVERSITIES:
            _, created = University.objects.get_or_create(
                name=name,
                defaults={
                    "short_name": short_name,
                    "state": state,
                },
            )

            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Done. {created_count} new institutions added."
            )
        )