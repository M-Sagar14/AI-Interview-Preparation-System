import json
import requests
import logging
import google.generativeai as genai
from django.conf import settings

logger = logging.getLogger(__name__)

class GeminiService:
    @staticmethod
    def get_api_key():
        return getattr(settings, 'GEMINI_API_KEY', '')

    @staticmethod
    def is_configured():
        return bool(GeminiService.get_api_key())

    @staticmethod
    def _call_gemini_api(prompt, system_instruction=None):
        api_key = GeminiService.get_api_key()

        if not api_key:
            print("Debug Gemini API: API Key NOT detected.")
            logger.warning("Gemini API key is not configured. Falling back to mock responses.")
            return None

        print("Debug Gemini API: API Key detected.")

        try:
            genai.configure(api_key=api_key)

           
            available_models = []
            try:
                available_models = [m.name.split('/')[-1] for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
            except Exception as le:
                logger.error(f"Failed to query available models: {le}")

            preferred_models = ["gemini-1.5-flash", "gemini-flash-latest", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3.6-flash", "gemini-3.7-flash"]
            
            models_to_try = [m for m in preferred_models if m in available_models]
            
           
            if not models_to_try:
                flash_models = [m for m in available_models if "flash" in m]
                if flash_models:
                    models_to_try = flash_models
                elif available_models:
                    models_to_try = [available_models[0]]
                else:
                    models_to_try = ["gemini-1.5-flash"]

            response_text = None
            last_error = None

            full_prompt = prompt
            if system_instruction:
                full_prompt = system_instruction + "\n\n" + prompt

            generation_config = {}
            if "json" in prompt.lower() or (system_instruction and "json" in system_instruction.lower()):
                generation_config = {"response_mime_type": "application/json"}

            
            for model_name in models_to_try:
                print(f"Debug Gemini API: Trying model {model_name}...")
                try:
                    model = genai.GenerativeModel(model_name)
                    response = model.generate_content(full_prompt, generation_config=generation_config)
                    if response and response.text:
                        response_text = response.text
                        print(f"Debug Gemini API: Response successfully received using model {model_name}.")
                        break
                    else:
                        print(f"Debug Gemini API: Empty response received from model {model_name}.")
                except Exception as e:
                    last_error = e
                    print(f"Debug Gemini API: Model {model_name} failed: {e}")
                  
                    continue

            if response_text is not None:
                return response_text

            if last_error:
                raise last_error
            return None

        except Exception as e:
            print("Gemini API Error after trying all models:", e)
            logger.error(f"Gemini API Error after trying all models: {str(e)}")
            return None

    @classmethod
    def extract_skills_from_resume(cls, parsed_text):
        """
        Parses resume raw text to extract structured skills, technologies, education and experience.
        """
        if not parsed_text:
            return cls._get_mock_resume_extraction()

        prompt = (
            "Analyze the following resume text and extract the key skills, list of technologies, "
            "education summary, and work experience summary.\n\n"
            f"Resume Content:\n{parsed_text}\n\n"
            "Return the response in a strict JSON format with keys:\n"
            "{\n"
            "  \"skills\": \"comma, separated, skills\",\n"
            "  \"technologies\": [\"Tech1\", \"Tech2\"],\n"
            "  \"education\": \"Brief summary of education\",\n"
            "  \"experience\": \"Brief summary of experience\"\n"
            "}"
        )

        response_text = cls._call_gemini_api(prompt)
        if response_text:
            try:
                
                cleaned = response_text.strip()
                if cleaned.startswith("```json"):
                    cleaned = cleaned[7:]
                if cleaned.endswith("```"):
                    cleaned = cleaned[:-3]
                return json.loads(cleaned.strip())
            except Exception as e:
                logger.error(f"Failed to parse Gemini response as JSON: {response_text}. Error: {e}")
        
        return cls._get_mock_resume_extraction(parsed_text)

    @classmethod
    def generate_questions(cls, resume_skills, job_role_title, mode, num_questions=5):
        """
        Generates interview questions based on candidate's skills, job role, and interview mode.
        """
        prompt = (
            f"You are an expert interviewer for the job role: {job_role_title}.\n"
            f"Candidate's resume skills: {resume_skills or 'Not specified'}.\n"
            f"Interview Mode: {mode} (technical / hr / aptitude).\n"
            f"Generate exactly {num_questions} questions appropriate for this candidate and role.\n"
            f"Guidelines:\n"
            f"- If technical: Generate specific coding, system design, framework, or architectural questions based on their skills.\n"
            f"- If hr: Generate behavioral, situational, teamwork, and cultural-fit questions.\n"
            f"- If aptitude: Generate logical reasoning, math puzzle, or critical problem-solving questions.\n\n"
            "Return the output as a strict JSON array of objects with the keys 'question_text', 'category', and 'difficulty'.\n"
            "Example:\n"
            "[\n"
            "  {\"question_text\": \"How do you manage state in a large application?\", \"category\": \"technical\", \"difficulty\": \"medium\"}\n"
            "]"
        )

        system_instruction = "You are a professional hiring manager. Only reply with the requested JSON array."
        response_text = cls._call_gemini_api(prompt, system_instruction=system_instruction)
        
        if response_text:
            try:
                cleaned = response_text.strip()
                if cleaned.startswith("```json"):
                    cleaned = cleaned[7:]
                if cleaned.endswith("```"):
                    cleaned = cleaned[:-3]
                return json.loads(cleaned.strip())
            except Exception as e:
                logger.error(f"Failed to parse Gemini questions JSON: {response_text}. Error: {e}")

        return cls._get_mock_questions(job_role_title, mode, num_questions)

    @classmethod
    def evaluate_answers(cls, questions_and_answers_list, job_role_title, mode):
        """
        Evaluates the candidate's answers for an interview session.
        questions_and_answers_list format: [{'question_text': '...', 'answer_text': '...'}]
        """
        prompt = (
            f"You are an expert technical interviewer. Evaluate the candidate's answers for a {job_role_title} role in a {mode} mock interview.\n\n"
            "Here is the list of questions and candidate's answers:\n"
            f"{json.dumps(questions_and_answers_list, indent=2)}\n\n"
            "Evaluate each answer based on the given question.\n\n"
            "Please analyze the answers and return a JSON object with overall metrics and individual question evaluation. "
            "IMPORTANT guidelines for each question's evaluation:\n"
            "- Always provide a full, detailed correct answer (not short).\n"
            "- Explain the solution step-by-step in simple terms. Show reasoning or logic used. If it is a numerical or puzzle question, explain how to solve it.\n"
            "- Evaluate the candidate: detail what they did right, and what is missing or incorrect. Never say 'too brief' without explaining.\n"
            "- Be clear, structured, and beginner-friendly.\n\n"
            "Return response in clean JSON format with the following keys:\n"
            "{\n"
            "  \"overall_score\": 75,\n"
            "  \"strengths\": \"Bullet points or summary of overall strengths\",\n"
            "  \"weaknesses\": \"Bullet points or summary of areas where candidate needs improvement\",\n"
            "  \"suggestions\": \"Specific advice to improve\",\n"
            "  \"answers_evaluation\": [\n"
            "     {\n"
            "       \"question_text\": \"Question text here\",\n"
            "       \"answer_text\": \"Candidate's answer text here\",\n"
            "       \"correct_answer\": \"Provide the correct answer clearly and completely here\",\n"
            "       \"explanation\": \"Step-by-step explanation of the solution in simple terms, showing logic/reasoning/solution calculation\",\n"
            "       \"candidate_evaluation\": \"Analysis of what the candidate did right and what was missing or incorrect\",\n"
            "       \"score\": 80,\n"
            "       \"improvement_suggestion\": \"Specific actionable advice to improve this response\"\n"
            "     }\n"
            "  ]\n"
            "}"
        )

        system_instruction = "You are an expert technical interviewer and evaluator. Return the exact JSON structure specified."
        response_text = cls._call_gemini_api(prompt, system_instruction=system_instruction)
        
        if response_text:
            try:
                cleaned = response_text.strip()
                if cleaned.startswith("```json"):
                    cleaned = cleaned[7:]
                if cleaned.endswith("```"):
                    cleaned = cleaned[:-3]
                return json.loads(cleaned.strip())
            except Exception as e:
                logger.error(f"Failed to parse Gemini evaluation JSON: {response_text}. Error: {e}")

        return cls._get_mock_evaluation(questions_and_answers_list, job_role_title, mode)

    @staticmethod
    def _get_mock_resume_extraction(parsed_text=""):
        return {
            "skills": "Python, Django, JavaScript, HTML, CSS, SQL, Git",
            "technologies": ["Python", "Django", "JavaScript", "SQLite", "HTML5", "CSS3", "Git"],
            "education": "Bachelor of Science in Computer Science (Mock Data - Configure GEMINI_API_KEY in .env)",
            "experience": "2+ years of software development experience building web applications (Mock Data - Configure GEMINI_API_KEY in .env)"
        }

    @staticmethod
    def _get_mock_questions(job_role, mode, num_questions):
        mock_data = {
            "technical": [
                {"question_text": "What is the difference between a list and a tuple in Python?", "category": "technical", "difficulty": "easy"},
                {"question_text": "Explain how Django's middleware works.", "category": "technical", "difficulty": "medium"},
                {"question_text": "What are indexes in database tables, and how do they improve query performance?", "category": "technical", "difficulty": "medium"},
                {"question_text": "How does Python handle memory management and garbage collection?", "category": "technical", "difficulty": "hard"},
                {"question_text": "Describe the differences between REST and GraphQL APIs.", "category": "technical", "difficulty": "medium"},
            ],
            "hr": [
                {"question_text": "Tell me about a time you faced a difficult challenge at work and how you overcame it.", "category": "hr", "difficulty": "medium"},
                {"question_text": "Why do you want to work as a " + job_role + "?", "category": "hr", "difficulty": "easy"},
                {"question_text": "How do you handle conflict or differing opinions within a software development team?", "category": "hr", "difficulty": "medium"},
                {"question_text": "Where do you see yourself in five years in terms of your technical career?", "category": "hr", "difficulty": "easy"},
                {"question_text": "How do you prioritize tasks when working under tight deadlines with multiple project features?", "category": "hr", "difficulty": "medium"},
            ],
            "aptitude": [
                {"question_text": "A train passes a station platform in 36 seconds and a man standing on the platform in 20 seconds. If the speed of the train is 54 km/hr, what is the length of the platform?", "category": "aptitude", "difficulty": "medium"},
                {"question_text": "If 5 workers can build 5 tables in 5 days, how many days will it take 100 workers to build 100 tables?", "category": "aptitude", "difficulty": "easy"},
                {"question_text": "Solve: What comes next in the sequence? 2, 6, 12, 20, 30, ?", "category": "aptitude", "difficulty": "easy"},
                {"question_text": "You have 8 identical-looking gold coins, but one is fake and slightly lighter than the rest. Using a balance scale, what is the minimum number of weighings needed to find the fake coin?", "category": "aptitude", "difficulty": "hard"},
                {"question_text": "If a doctor gives you 3 pills and tells you to take one every half hour, how long will they last?", "category": "aptitude", "difficulty": "easy"},
            ]
        }
        
       
        questions = list(mock_data.get(mode, mock_data['technical']))
        import random
        random.shuffle(questions)
        return questions[:num_questions]

    @staticmethod
    def _get_mock_evaluation(questions_and_answers_list, job_role, mode):
        
        total_score = 0
        answers_eval = []
        
        for qa in questions_and_answers_list:
            q_text = qa.get('question_text', '')
            ans = qa.get('answer_text', '')
            length = len(ans) if ans else 0
            
            if length == 0:
                score = 0
                evaluation = "The candidate did not provide any answer to this question. No technical details or approach could be assessed."
                suggestion = "Ensure you provide an answer for every question. Even a partial answer detailing your initial logical approach is valuable for evaluation."
            elif length < 20:
                score = 45
                evaluation = "The candidate provided an extremely brief response. While they mentioned a high-level reference, they failed to provide any technical depth, logic descriptions, or examples."
                suggestion = "Elaborate extensively. Define the primary term, explain the step-by-step logic behind it, and illustrate with a brief code scenario or real-world example from your past work."
            elif length < 80:
                score = 70
                evaluation = "The candidate correctly identified the core definition and outlined the basic solution. However, they omitted key structural details, potential edge cases, and optimization possibilities."
                suggestion = "Go beyond the basics. Discuss underlying architecture (e.g. memory management, database index trees) or frameworks features (e.g. middleware pipelines) to demonstrate deep capability."
            else:
                score = 88
                evaluation = "The candidate provided a comprehensive, detailed answer. They demonstrated solid theoretical understanding, mapped out step-by-step logic, and integrated practical considerations."
                suggestion = "Excellent response. To elevate this further, detail potential performance bottlenecks, scale constraints, or applicable clean architecture principles (e.g., SOLID)."
                
            total_score += score
            
           
            correct_ans_str = (
                f"For the question '{q_text}', a complete correct response should start with a clear, standard definition "
                "of the subject. It should list core mechanisms (e.g. components, lifecycle hooks, syntax commands), "
                "cover critical optimization strategies (such as database query indexing or algorithmic complexity), "
                "and explain real-world usage patterns. In HR behavioral prompts, the STAR (Situation, Task, Action, Result) "
                "framework should be utilized. For numerical/logic puzzles, the mathematical formulas and solution must be shown."
            )
            
            explanation_str = (
                "Step 1: Deconstruct the problem requirements and identify underlying core concepts.\n"
                "Step 2: Formulate the solution logic or mathematical execution steps.\n"
                "Step 3: Detail step-by-step implementations, showing why specific choices are made (e.g., why a dictionary is chosen over a list for O(1) lookups)."
            )
            
            answers_eval.append({
                "question_text": q_text,
                "answer_text": ans,
                "correct_answer": correct_ans_str + " (Mock Data - Configure GEMINI_API_KEY in .env)",
                "explanation": explanation_str + " (Mock Data - Configure GEMINI_API_KEY in .env)",
                "candidate_evaluation": evaluation + " (Mock Data - Configure GEMINI_API_KEY in .env)",
                "score": score,
                "improvement_suggestion": suggestion + " (Mock Data - Configure GEMINI_API_KEY in .env)"
            })
            
        avg_score = int(total_score / len(questions_and_answers_list)) if questions_and_answers_list else 0
        
        return {
            "overall_score": avg_score,
            "strengths": "- Attempted the core challenges of the mock interview.\n- Demonstrated foundational recognition of technical terminology.",
            "weaknesses": "- Explanations are too brief and lack clear, step-by-step reasoning or mathematical breakdown.\n- Did not elaborate on implementation details, syntax structures, or behavioral frameworks.",
            "suggestions": "Set your GEMINI_API_KEY in the `.env` configuration file to unlock full live evaluations, complete correct solutions, step-by-step logic breakdowns, and advanced suggestions.",
            "answers_evaluation": answers_eval
        }
