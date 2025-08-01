#primary to sub modules
import requests
from bs4 import BeautifulSoup
import pandas as pd
import pika
import json

URLs = [
    "https://www.examveda.com/mcq-question-on-computer-fundamentals/",
    "https://www.examveda.com/mcq-question-on-c-program/",
    "https://www.examveda.com/mcq-question-on-java-program/",
    "https://www.examveda.com/mcq-question-on-c-plus-plus-programming/",
    "https://www.examveda.com/mcq-question-on-data-structure/",
    "https://www.examveda.com/mcq-question-on-database/",
    "https://www.examveda.com/mcq-question-on-javascript/",
    "https://www.examveda.com/mcq-question-on-php/"

]
HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

def extract_links_in_section(URLs):
  """
  There are sub sections available in the URLs defined above, this function extracts link of all sections from URL given.
  returns a pandas dataframe 
  """
  links = []
  for url in URLs:
    response = requests.get(url, headers=HEADERS)
    soup = BeautifulSoup(response.content, "html.parser")

    section = soup.select_one("div.page-content.page-shortcode")
    if not section:
        return pd.DataFrame(columns=["title", "link"])



    for a_tag in section.find_all("a", href=True, title=True):
        title = a_tag["title"].strip()
        href = a_tag["href"].strip()
        links.append({"title": title, "link": href})
    #handling default section
    links.append({"title":"MySQL MCQ Question for Practice","link":"https://www.examveda.com/mysql/practice-mcq-question-on-mysql-miscellaneous/"})

  return pd.DataFrame(links)

def pushToQueue(data,chan):
    chan.basic_publish(
        exchange='',  #direct exchange
        routing_key=QueueName,  # routing key is queue name in case of direct exchnage
        body=json.dumps(data),  # data packate to be sent
        properties=pika.BasicProperties(delivery_mode=2) # to make message persistent in case of rabbitmq restart
    )
    print('Data pushed to queue')


def extract_article_links(URLs,chan):
  """
  For every section mcqs are present in paginatied format, this function extracts all paginated links 

  push to rabbit queue
  """
  links = []
  for url in URLs:
    # print(url)
    response = requests.get(url, headers=HEADERS)
    soup = BeautifulSoup(response.content, "html.parser")



    section = soup.select_one("article > div.page-content.chapter-section")
    if not section:
        pushToQueue({
            "text": "text",
            "title": "title",
            "link": url
        },chan)


    else:
      for a_tag in section.find_all("a", href=True):
          text = a_tag.get_text(strip=True)
          title = a_tag.get("title", "").strip()
          href = a_tag["href"].strip()


          pushToQueue({
              "text": text,
              "title": title,
              "link": href
          },chan)
      pushToQueue({"text":"MySQL MCQ Question for Practice","title":"MySQL MCQ Question for Practice","link":"https://www.examveda.com/mysql/practice-mcq-question-on-mysql-miscellaneous/"},chan)


print('Extracting List of subjects...')
df_links = extract_links_in_section(URLs)
print('Extracted List of subjects...')
URLs = df_links['link'].to_list()
try:
    conn = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
    chan = conn.channel()
    QueueName = 'MCQ_LINK_QUEUE'


    print('Publishing Data to Queue...')

    extract_article_links(URLs,chan)
except:
   print('Error occured while connecting to RMQ')


