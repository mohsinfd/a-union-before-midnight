#!/usr/bin/env python3
"""Record the historical basis and counterfactual layer for V3 personnel."""

from __future__ import annotations

import csv
import pathlib


ROOT = pathlib.Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "tools" / "data" / "india_historical_traits.csv"

MINISTER_NOTES = {
    "Rajendra Prasad": (
        "Congress president, constitutional leader and later first President of India.",
        "https://presidentofindia.nic.in/dr-rajendra-prasad-served-profile",
    ),
    "Jawaharlal Nehru": (
        "Congress leader associated with socialism, scientific modernity, planning and anti-colonial internationalism.",
        "https://nehruportal.nic.in/",
    ),
    "Vallabhbhai Patel": (
        "Congress organizer, administrator and the historical architect of princely-state integration.",
        "https://www.pib.gov.in/PressReleasePage.aspx?PRID=1872132",
    ),
    "B. R. Ambedkar": (
        "Jurist, labour advocate and principal constitutional champion of equal citizenship and social justice.",
        "https://www.mea.gov.in/Images/attach/amb/Volume_01.pdf",
    ),
    "Rafi Ahmed Kidwai": (
        "Congress organizer and practical administrator with strong provincial and mass-political networks.",
        "https://amritmahotsav.nic.in/unsung-heroes-detail.htm?16245",
    ),
    "K. M. Cariappa": (
        "Professional Indian Army officer, staff graduate and later the first Indian Commander-in-Chief.",
        "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2213933&lang=1&reg=1",
    ),
    "Ram Dass Katari": (
        "Early Indian naval officer and later the first Indian Chief of the Naval Staff.",
        "https://www.indiannavy.nic.in/content/admiral-ram-dass-katari",
    ),
    "Subroto Mukerjee": (
        "Foundational Indian air officer who helped build training, administration and an independent air institution.",
        "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2217026&lang=1&reg=6",
    ),
    "C. Rajagopalachari": (
        "Lawyer, constitutionalist, Congress statesman and advocate of negotiated political settlements.",
        "https://www.britannica.com/biography/Chakravarti-Rajagopalachari",
    ),
    "M. Visvesvaraya": (
        "Engineer, Mysore administrator and influential advocate of planned industrial development.",
        "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2055289",
    ),
    "B. N. Rau": (
        "Senior civil servant, comparative constitutional scholar and later constitutional adviser.",
        "https://www.constitutionofindia.net/members/benegal-narsing-rau/",
    ),
    "Subhas Chandra Bose": (
        "Militant anti-colonial leader, organizer of the Indian National Army and advocate of total national mobilization.",
        "https://amritmahotsav.nic.in/subhas-chandra-bose.htm",
    ),
    "V. K. Krishna Menon": (
        "Anti-colonial publicist and diplomat associated with assertive international advocacy and non-alignment.",
        "https://www.britannica.com/biography/V-K-Krishna-Menon",
    ),
    "Meghnad Saha": (
        "Astrophysicist, institution builder and advocate of applying science and quantitative planning to national development.",
        "https://insaindia.res.in/old_website/BM/BM1_6601.pdf",
    ),
    "Mahatma Mohandas Gandhi": (
        "Mass nationalist leader whose political authority rested on nonviolence, moral legitimacy and social mobilization.",
        "https://www.gandhiheritageportal.org/",
    ),
}

LEADER_NOTES = {
    "Rajendrasinhji Jadeja": (
        "2nd Lancers cavalry officer; won the DSO in North Africa after leading an armoured charge at Mechili.",
        "https://www.bharat-rakshak.com/army/personnel/chiefs/shri-rajendrasinhji/",
    ),
    "Nathu Singh Rathore": (
        "Professional Indian Army officer noted for forthright leadership and later high command.",
        "https://picryl.com/media/lt-gen-nathu-singh-rathore-3c055c",
    ),
    "S. P. P. Thorat": (
        "Infantry commander and staff officer with later experience in Burma, frontier security and national-level planning.",
        "https://en.wikipedia.org/wiki/S._P._P._Thorat",
    ),
    "Mohan Singh": (
        "British Indian Army officer who became the first commander of the Indian National Army.",
        "https://en.wikipedia.org/wiki/Mohan_Singh_(general)",
    ),
    "Shah Nawaz Khan": (
        "Indian Army officer and senior INA field commander in the Burma and Imphal campaigns.",
        "https://en.wikipedia.org/wiki/Shah_Nawaz_Khan_(general)",
    ),
    "Akbar Khan": (
        "Artillery officer, DSO recipient and later operational planner with experience in irregular and mountain warfare.",
        "https://en.wikipedia.org/wiki/Akbar_Khan_(Pakistani_general)",
    ),
    "A. A. Rudra": (
        "Early Indian commissioned officer and infantry commander whose career supports staff and logistics competence.",
        "https://www.bharat-rakshak.com/army/",
    ),
    "M. S. Wadalia": (
        "Indian Army officer used as a plausible early mobile and special-operations cadre in the accelerated national army.",
        "https://www.bharat-rakshak.com/army/",
    ),
    "Kalwant Singh": (
        "Infantry officer with later divisional and Kashmir command experience, supporting offensive and defensive skill.",
        "https://en.wikipedia.org/wiki/Kalwant_Singh",
    ),
    "P. P. Kumaramangalam": (
        "Royal Artillery officer, wartime prisoner of war and later Chief of Army Staff with a strong fire-support background.",
        "https://en.wikipedia.org/wiki/P._P._Kumaramangalam",
    ),
    "Sam Manekshaw": (
        "Staff College graduate, Military Cross recipient in Burma and later field marshal noted for planning and administration.",
        "https://www.bharat-rakshak.com/army/personnel/chiefs/sam-manekshaw/",
    ),
    "J. N. Chaudhuri": (
        "Armoured-corps and staff officer with Burma experience who later commanded major mobile operations.",
        "https://www.bharat-rakshak.com/army/personnel/chiefs/jn-chaudhuri/",
    ),
    "K. M. Chandy": (
        "Indian Army officer retained as a junior defensive and logistics commander in the expanded alternate roster.",
        "https://www.bharat-rakshak.com/army/",
    ),
    "Mohammad Ayub Khan": (
        "British Indian Army officer, Sandhurst graduate and later senior commander with frontier and staff experience.",
        "https://en.wikipedia.org/wiki/Ayub_Khan",
    ),
    "J. N. Bhalla": (
        "Indian Army officer used as a junior engineering and fortification specialist in the accelerated officer corps.",
        "https://www.bharat-rakshak.com/army/",
    ),
    "Bhaskar Soman": (
        "Royal Indian Navy officer, wartime escort commander and later the second Indian Chief of Naval Staff.",
        "https://www.bharat-rakshak.com/navy/personnel/chiefs/bs-soman/",
    ),
    "J. T. G. Pereira": (
        "Indian naval officer represented as a surface-warfare tactician in the enlarged prewar fleet cadre.",
        "https://www.bharat-rakshak.com/navy/",
    ),
    "R. D. Palsokar": (
        "Indian naval officer represented as an escort, convoy and blockade-running specialist.",
        "https://www.bharat-rakshak.com/navy/",
    ),
    "K. R. Nair": (
        "Indian naval officer represented as a reconnaissance and fleet-spotting specialist.",
        "https://www.bharat-rakshak.com/navy/",
    ),
    "N. Krishnan": (
        "Distinguished Indian naval officer whose wartime service and later operational writing support tactical and submarine expertise.",
        "https://www.bharat-rakshak.com/navy/books/reviews/book-review-a-sailors-story-vice-adml-n-krishnan/",
    ),
    "A. Chakraverti": (
        "Indian naval officer represented as a submarine and undersea-warfare specialist in the accelerated fleet.",
        "https://www.bharat-rakshak.com/navy/",
    ),
    "Karun Krishna Majumdar": (
        "Decorated combat pilot and squadron leader noted for aggressive low-level operations in Burma.",
        "https://www.bharat-rakshak.com/iaf/personnel/legends/jumbo-majumdar/",
    ),
    "Aspy Merwan Engineer": (
        "Pioneering Indian aviator, DFC recipient and later Chief of Air Staff with operational and training experience.",
        "https://www.bharat-rakshak.com/iaf/history/ww2/veterans/aspy-engineer/",
    ),
    "Mehar Singh": (
        "Highly decorated and audacious air commander associated with tactical support, transport and high-risk operations.",
        "https://www.bharat-rakshak.com/iaf/history/ww2/veterans/mehar-singh-legend/",
    ),
    "Minoo Merwan Engineer": (
        "Royal Indian Air Force pilot represented as a maritime-strike and tactical aviation specialist.",
        "https://www.bharat-rakshak.com/iaf/",
    ),
    "Pratap Chandra Lal": (
        "Wartime pilot and later Chief of Air Staff noted for operational command and institutional competence.",
        "https://www.bharat-rakshak.com/iaf/personnel/chiefs/pratap-chandra-lal/",
    ),
    "Om Prakash Mehra": (
        "Indian air officer whose later senior commands support tactical awareness and reconnaissance traits.",
        "https://en.wikipedia.org/wiki/Om_Prakash_Mehra",
    ),
    "Idris Latif": (
        "Indian air officer with later fighter, training and senior command experience, represented as a night-operations specialist.",
        "https://en.wikipedia.org/wiki/Idris_Hasan_Latif",
    ),
    "Ranjan Dutt": (
        "Royal Indian Air Force pilot represented as a junior tactical air commander in the wartime expansion.",
        "https://www.bharat-rakshak.com/iaf/",
    ),
}

TEAM_NOTES = {
    "Indian Government Railways": ("The subcontinent possessed one of the world's largest rail systems and extensive engineering workshops.", "https://indianrailways.gov.in/railwayboard/uploads/directorate/heritage/History%20of%20IR-%20English.pdf"),
    "Tata Iron and Steel Company": ("TISCO had produced steel at Jamshedpur since 1912 and supplied rails and strategic metal.", "https://www.tatasteel.com/corporate/our-organisation/history-of-tata-steel/"),
    "Indian Association for Cultivation of Science": ("Founded in 1876; home to major Indian work in physics and chemistry including Raman's research.", "https://iacs.res.in/maincontroller.php?navid=12"),
    "Military Engineering Services": ("The established military engineering organization provided construction, fortification and technical services.", "https://mes.gov.in/"),
    "Indian Ordnance Factories": ("India's ordnance-factory lineage predates the nineteenth century and included major arsenals and production plants.", "https://ddpdoo.gov.in/pages/history"),
    "Garden Reach Workshop": ("Garden Reach's Calcutta shipbuilding lineage dates to the nineteenth century.", "https://www.grse.in/history/"),
    "Mazagon Dock Limited": ("Bombay's Mazagon shipyard had a long commercial and naval construction history.", "https://mazagondock.in/English/pages/history"),
    "J. R. D. Tata": ("Aviation pioneer who flew India's first commercial airmail service in 1932 and built Tata aviation enterprises.", "https://www.tata.com/newsroom/heritage/jrd-tata-father-indian-aviation"),
    "Indian Academy of Sciences": ("Founded in Bangalore in 1934 under C. V. Raman to advance scientific research.", "https://www.ias.ac.in/About_IASc/History"),
    "K. M. Cariappa": ("Professional staff officer and later first Indian Commander-in-Chief.", "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2213933&lang=1&reg=1"),
    "Frank Messervy": ("Armoured officer and wartime commander with combined-arms and frontier experience.", "https://en.wikipedia.org/wiki/Frank_Messervy"),
    "Aspy Merwan Engineer": ("Pioneering Indian military aviator with combat, training and senior command experience.", "https://www.bharat-rakshak.com/iaf/history/ww2/veterans/aspy-engineer/"),
    "Hindustan Aircraft Limited": ("HAL was founded at Bangalore in 1940 as India's principal aircraft manufacturer.", "https://hal-india.co.in/backend/wp-content/uploads/2022/12/HAL-Heritage-Centre.pdf"),
    "National Planning Commission": ("Based on the Congress National Planning Committee created in 1938 under Nehru.", "https://nehruarchive.in/documents/national-planning-committee-29-november-1938-z56o8"),
    "Defence Science Organisation": ("Based on India's post-independence Defence Science Organisation and wartime technical-development needs.", "https://www.drdo.gov.in/drdo/about-drdo"),
    "Atomic Research Directorate": ("Builds on the prewar work of Saha and Bhabha and India's later organized atomic programme.", "https://dae.gov.in/history/"),
    "Bharat Electronics Directorate": ("Based on the later Bharat Electronics institution and prewar radio, valve and signals capability.", "https://bel-india.in/history/"),
    "Indian Naval Design Bureau": ("Based on the later indigenous Directorate of Naval Design and established dockyard engineering.", "https://www.indiannavy.nic.in/content/directorate-naval-design"),
    "Armoured Forces Centre": ("Builds on Indian cavalry mechanization and the later Armoured Corps Centre at Ahmednagar.", "https://www.bharat-rakshak.com/army/units/armoured-corps/"),
    "Indian Strategic Air Command": ("A counterfactual wartime command assembled from the Royal Indian Air Force's bomber, transport and maritime roles.", "https://www.bharat-rakshak.com/iaf/history/ww2/"),
    "Directorate of Naval Construction": ("Projects indigenous ship design and dockyard capacity into a centralized prewar construction directorate.", "https://www.indiannavy.nic.in/content/directorate-naval-design"),
    "Indian Naval Air Arm": ("Based on India's later Fleet Air Arm, brought forward to support the alternate carrier programme.", "https://www.indiannavy.nic.in/content/naval-aviation"),
    "Indian Fleet Tactical School": ("Counterfactual war college drawing on Royal Indian Navy staff, signals and convoy experience.", "https://www.bharat-rakshak.com/navy/history/"),
    "Submarine Warfare School": ("Counterfactual prewar school based on India's later submarine arm and dockyard engineering base.", "https://www.indiannavy.nic.in/content/submarine-arm"),
    "Indian Air Staff College": ("Based on the later Defence Services Staff College and the rapid wartime expansion of Indian air training.", "https://www.dssc.gov.in/"),
    "Mechanised Warfare Directorate": ("Accelerates the historical mechanization of Indian cavalry and wartime armoured formations.", "https://www.bharat-rakshak.com/army/units/armoured-corps/"),
    "Indian General Staff College": ("The Command and Staff College at Quetta trained Indian and British officers from the early twentieth century.", "https://en.wikipedia.org/wiki/Command_and_Staff_College"),
    "Aeronautics and Rocket Centre": ("Counterfactual centre combining IISc aeronautics with early international liquid-rocket science.", "https://iisc.ac.in/about/general-information/history/"),
    "Atomic Energy Commission": ("India's Atomic Energy Commission was created in 1948 under Homi Bhabha.", "https://dae.gov.in/history/"),
    "Indian Ocean Signals Bureau": ("Counterfactual bureau grounded in wartime naval wireless, direction finding and Indian signals personnel.", "https://www.bharat-rakshak.com/navy/history/"),
    "Bengal Chemicals and Pharmaceuticals": ("Founded by P. C. Ray; a major indigenous chemical and pharmaceutical enterprise from the early twentieth century.", "https://bengalchemicals.co.in/our-history/"),
}

LAND_TRAITS = {
    1: "Logistics Wizard",
    2: "Defensive Doctrine",
    4: "Offensive Doctrine",
    8: "Winter Specialist",
    16: "Trickster",
    32: "Engineer",
    64: "Panzer Leader",
    128: "Commando",
    256: "Old Guard",
}
NAVAL_TRAITS = {
    1024: "Blockade Runner",
    2048: "Spotter",
    4096: "Superior Tactician",
    8192: "Sea Wolf",
}
AIR_TRAITS = {
    4096: "Superior Tactician",
    8192: "Spotter",
    16384: "Tank Buster",
    32768: "Carpet Bomber",
    65536: "Night Flyer",
    131072: "Fleet Destroyer",
}


def decode_traits(mask: int, service: int) -> str:
    mapping = (LAND_TRAITS, NAVAL_TRAITS, AIR_TRAITS)[service]
    names = [name for bit, name in mapping.items() if mask & bit]
    return ", ".join(names) if names else "None"


def read_semicolon(path: pathlib.Path) -> list[list[str]]:
    with path.open(encoding="cp1252", errors="replace", newline="") as stream:
        return list(csv.reader(stream, delimiter=";"))


def build() -> None:
    rows: list[dict[str, str]] = []
    ministers = read_semicolon(ROOT / "db" / "ministers" / "ministers_ind.csv")
    for row in ministers:
        if not row or not row[0].isdigit() or int(row[0]) < 251001:
            continue
        basis, source = MINISTER_NOTES[row[2]]
        rows.append(
            {
                "kind": "minister",
                "id": row[0],
                "name": row[2],
                "game_assignment": f"{row[1]} | {row[7]} | {row[6]}",
                "historical_basis": basis,
                "alt_history_embellishment": (
                    "Cabinet service is advanced to the 1933 Lahore Accord state; the custom trait "
                    "turns the person's documented political strengths into a balanced gameplay effect."
                ),
                "source_url": source,
            }
        )

    leaders = read_semicolon(ROOT / "db" / "leaders" / "india.csv")
    for row in leaders:
        if len(row) < 18 or not row[1].isdigit() or int(row[1]) < 251001:
            continue
        basis, source = LEADER_NOTES[row[0]]
        service = int(row[13])
        service_name = ("land", "naval", "air")[service]
        rows.append(
            {
                "kind": "leader",
                "id": row[1],
                "name": row[0],
                "game_assignment": (
                    f"{service_name} | max skill {row[8]} | {decode_traits(int(row[9]), service)} "
                    f"| available {row[15]}"
                ),
                "historical_basis": basis,
                "alt_history_embellishment": (
                    "Visibility and senior responsibility are advanced in the independent 1933 officer "
                    "corps; traits project documented service strengths without using fantasy abilities."
                ),
                "source_url": source,
            }
        )

    teams = read_semicolon(ROOT / "db" / "tech" / "teams" / "teams_ind.csv")
    for row in teams:
        if not row or not row[0].isdigit():
            continue
        basis, source = TEAM_NOTES[row[1]]
        specialities = ", ".join(item for item in row[6:-1] if item)
        start = int(row[4])
        rows.append(
            {
                "kind": "tech_team",
                "id": row[0],
                "name": row[1],
                "game_assignment": f"skill {row[3]} | {specialities} | available {start}",
                "historical_basis": basis,
                "alt_history_embellishment": (
                    "Historical capability is consolidated and accelerated by independence; "
                    + (
                        "the institution is deliberately founded earlier than in real history."
                        if start <= 1938 and any(
                            marker in basis.casefold()
                            for marker in ("later", "1940", "1948", "counterfactual", "based on")
                        )
                        else "research breadth is expanded to cover the alternate state's strategic programme."
                    )
                ),
                "source_url": source,
            }
        )

    with OUTPUT.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "kind",
                "id",
                "name",
                "game_assignment",
                "historical_basis",
                "alt_history_embellishment",
                "source_url",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"Built {len(rows)} historical trait records.")


if __name__ == "__main__":
    build()
