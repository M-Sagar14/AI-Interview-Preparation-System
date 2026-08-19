import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'interview_prep.settings')
django.setup()

from interviews.models import JobRole

roles = [
    {
        "title": "Java Developer",
        "description": "Enterprise software developer specializing in Java, Spring Boot, microservices, and SQL databases.",
        "key_skills": "Java, Spring Boot, Microservices, Hibernate, REST APIs, SQL, Maven, Git"
    },
    {
        "title": "Python Developer",
        "description": "Backend engineer focusing on Python applications, Django/Flask framework, automation scripting, and API integrations.",
        "key_skills": "Python, Django, Flask, PostgreSQL, RESTful APIs, Git, Docker, Celery"
    },
    {
        "title": "Full Stack Developer",
        "description": "Versatile developer capable of building both client-side frontend interfaces and server-side backend logic.",
        "key_skills": "HTML, CSS, JavaScript, React/Vue/Angular, Python, Django, Node.js, PostgreSQL, Git"
    },
    {
        "title": "AI/ML Engineer",
        "description": "Machine learning specialist focused on designing, building, and deploying AI models, data pipelines, and NLP applications.",
        "key_skills": "Python, PyTorch, TensorFlow, Machine Learning, Deep Learning, NLP, Gemini API, SQL, Pandas, NumPy"
    }
]

for role_data in roles:
    role, created = JobRole.objects.get_or_create(
        title=role_data["title"],
        defaults={
            "description": role_data["description"],
            "key_skills": role_data["key_skills"]
        }
    )
    if created:
        print(f"Created Job Role: {role.title}")
    else:
        print(f"Job Role already exists: {role.title}")
