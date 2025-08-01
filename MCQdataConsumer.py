#Extract data
import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
import psycopg2
import pika
import yaml
import os

def dbConn():
    try:
        file = 'dbConfig'
        base_dir = os.path.dirname(os.path.abspath(__file__))
        file_name = file + '.yaml'
        file_path = os.path.join(base_dir, file_name)
        with open(file_path, 'r') as file:
            config = yaml.safe_load(file)
        connInfo = config['pg']
        connection = psycopg2.connect(database=connInfo['dbname'], user=connInfo['user'], password=connInfo['password'], host=connInfo['host'], port=connInfo['port'])  
        return connection
    except Exception as e:
        print('db connection failed :- ',e)


def saveToDB(row,conn,cursor):

    query = '''
    INSERT INTO mcq_questions (title, question, options, answer, description)
    VALUES (%s, %s, %s, %s, %s)
    '''

    cursor.execute(query, (
        row['title'],
        row['question'],
        row['options'],
        row['answer'],
        row['description']
    ))

    conn.commit()

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

def scrape_mcqs(ch, method, properties, body):
    row = json.loads(body)
    
    url = row['link']
    response = requests.get(url, headers=HEADERS)
    soup = BeautifulSoup(response.content, "html.parser")


    print(f'scrapping data for {method.delivery_tag}')
    for article in soup.select("article.question"):
        if(article.select_one("div .question-main")):
            question_text = article.select_one("div .question-main").text


            options = []
            for p in article.select("div.question-options p"):
                label = p.select("label[for]")
                if label:
                    options.append(label[-1].text.strip())

            correct_index = article.select_one('input[type="hidden"][id^="answer_"]')
            answer_index = int(correct_index['value']) if correct_index else None
            correct_answer = options[answer_index - 1] if answer_index and 1 <= answer_index <= len(options) else None

            solution_div = article.select_one("div.answer_container div.page-content")
            solution_text = solution_div.get_text(separator="\n", strip=True) if solution_div else None
            solution_text = solution_text.split("Solution:")[-1]
            try:
                conn = dbConn()
                cursor = conn.cursor()
                saveToDB({
                    "title": row['title'],
                    "question": question_text,
                    "options": options,
                    "answer": correct_answer,
                    "description": solution_text
                },conn,cursor)

            except Exception as e:
                print('Error while insertion :- ',e)
    ch.basic_ack(delivery_tag=method.delivery_tag) #Manual Acknowledgment
    print(f'{method.delivery_tag} processed')
                   


connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))

channel = connection.channel()

channel.basic_qos(prefetch_count=10) #To avoid overloading the consumer with too many unacknowledged messages.
channel.basic_consume(queue='MCQ_LINK_QUEUE', on_message_callback=scrape_mcqs, auto_ack=False)
print("Starting process...")
channel.start_consuming()
