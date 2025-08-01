# MCQ_API_PROJECT



This project scrapes MCQ questions from a given URL, extracts data using BeautifulSoup, and stores it in a PostgreSQL database. It uses RabbitMQ to receive messages containing the URLs to scrape.

---

##  Requirements

- **PostgreSQL** (for storing MCQs)
- **RabbitMQ** (for queuing URLs)
- **Python 3.8+**
- **Pip (Python package manager)**

---

##  Database Setup

1. **Install PostgreSQL** and create a new database.
2. Inside that database, create the following table:

```sql
CREATE TABLE mcq_questions (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    question TEXT NOT NULL,
    options TEXT[] NOT NULL,
    answer TEXT NOT NULL,
    description TEXT
);
```
## RabbitMQ Setup
Install and start RabbitMQ.

Create a queue named : MCQ_LINK_QUEUE
You can do this from RabbitMQ management UI or via code/admin team.

## Configuration
Update your dbConfig.yaml file with your PostgreSQL connection details:
```
pg:
  dbname: your_db_name
  user: your_username
  password: your_password
  host: localhost
  port: 5432
```
 Make sure the queue name used in both the producer and consumer scripts matches:
MCQ_LINK_QUEUE

## Installing Dependencies
Make sure Python is installed. Then install required Python packages using:


pip install -r requirements.txt
```
requirements.txt
txt
Copy
Edit
beautifulsoup4
requests
pandas
psycopg2-binary
pika
pyyaml
```

This app uses manual acknowledgments in RabbitMQ to ensure safe message processing.

Messages must be JSON-formatted like:

json
Copy
Edit
{
  "title": "Computer Basics",
  "link": "https://example.com/mcq-page"
}
