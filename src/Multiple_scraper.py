from scraper import LinkedinScrapper
import json 
import os 
from dotenv import load_dotenv
import time 

POST_URL=[
      "https://www.linkedin.com/posts/klarna_through-the-nature-transformation-fund-activity-7391836754485555202-z2MU?utm_source=share&utm_medium=member_desktop&rcm=ACoAADzUcLcBZm6Fm3KykTDh-WWMcGkEJUXqC90",
      "https://www.linkedin.com/posts/klarna_fintechdesjahres-digifin25-klarna-activity-7391783850932314112-CmeX?utm_source=share&utm_medium=member_desktop&rcm=ACoAADzUcLcBZm6Fm3KykTDh-WWMcGkEJUXqC90",
      "https://www.linkedin.com/posts/klarna_klarna-klarnacard-fintech-activity-7391746196089782273-_Y6L?utm_source=share&utm_medium=member_desktop&rcm=ACoAADzUcLcBZm6Fm3KykTDh-WWMcGkEJUXqC90",
      "https://www.linkedin.com/posts/klarna_klarna-aboutyou-paylater60-activity-7391398427198148608-dElC?utm_source=share&utm_medium=member_desktop&rcm=ACoAADzUcLcBZm6Fm3KykTDh-WWMcGkEJUXqC90",
      "https://www.linkedin.com/posts/klarna_klarna-latitudefestival20-ticketmaster-activity-7391157237219663872-o5uO?utm_source=share&utm_medium=member_desktop&rcm=ACoAADzUcLcBZm6Fm3KykTDh-WWMcGkEJUXqC90",
      "https://www.linkedin.com/posts/klarna_shopping-online-just-got-even-smooother-activity-7391142132679512064--H-L?utm_source=share&utm_medium=member_desktop&rcm=ACoAADzUcLcBZm6Fm3KykTDh-WWMcGkEJUXqC90",
      "https://www.linkedin.com/posts/klarna_were-proud-to-be-featured-in-the-netherlands-activity-7392470928900648962-sfXl?utm_source=share&utm_medium=member_desktop&rcm=ACoAADzUcLcBZm6Fm3KykTDh-WWMcGkEJUXqC90",
      "https://www.linkedin.com/posts/klarna_klarna-x-ditur-case-study-activity-7392123588792717314-QTYT?utm_source=share&utm_medium=member_desktop&rcm=ACoAADzUcLcBZm6Fm3KykTDh-WWMcGkEJUXqC90",
      "https://www.linkedin.com/posts/klarna_ditl-carlos-i%C3%B1iguez-eshow-activity-7391122048229732352-qF5V?utm_source=share&utm_medium=member_desktop&rcm=ACoAADzUcLcBZm6Fm3KykTDh-WWMcGkEJUXqC90",
      "https://www.linkedin.com/posts/klarna_money2020-fintech-innovation-activity-7389700055806619650-3ihA?utm_source=share&utm_medium=member_desktop&rcm=ACoAADzUcLcBZm6Fm3KykTDh-WWMcGkEJUXqC90",
      "https://www.linkedin.com/posts/klarna_klarna-fintech-innovation-activity-7389315173456715778-Nnle?utm_source=share&utm_medium=member_desktop&rcm=ACoAADzUcLcBZm6Fm3KykTDh-WWMcGkEJUXqC90",
      "https://www.linkedin.com/posts/klarna_klarna-latitudefestival20-ticketmaster-activity-7391429010930679808-h83-?utm_source=share&utm_medium=member_desktop&rcm=ACoAADzUcLcBZm6Fm3KykTDh-WWMcGkEJUXqC90"
]


if __name__=="__main__":
    load_dotenv()
    email = os.getenv('LINKEDIN_EMAIL')
    password = os.getenv('LINKEDIN_PASSWORD')

    if not email or not password:
            raise ValueError("LinkedIn credentials not found in .env file!")

    scraper=LinkedinScrapper()
    all_costs=[]

    try:
        scraper.login(email, password)

        for url in POST_URL:
            try:
                post_data = scraper.scrape_post(url)
                comments = scraper.scrape_comments()
                post_data['comments'] = comments
                all_costs.append(post_data)
                time.sleep(8)
            except Exception as e:
                 print(f"Skipping the url {url}: {e} ")
                 continue
        
        with open("Data/raw/klarna_post_batch.json","w",encoding="utf-8") as f:
             json.dump(all_costs,f,indent=2,ensure_ascii=False)
    except Exception as e:
        print(e)
    
    finally:
         scraper.close()
                
