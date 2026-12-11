import json
import os
from xml.parsers.expat import model
from xmlrpc import client
import groq
from pydantic import BaseModel, Field   # Pydantic for data validation and settings management
from typing import List, Literal               # For type hinting with specific string values
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from groq import Groq,AuthenticationError, GroqError


load_dotenv()

app = FastAPI(title="Groq Workout API")


SYSTEM_PROMPT = (
    "You are an experienced certified personal trainer. Write safe, practical, "
    "well-structured weekly workout plans in Markdown. Use a short intro, then one "
    "'### Day N: <focus>' section per training day with a table of exercises "
    "(Exercise | Sets | Reps/Time | Rest | Notes), a warm-up and cool-down line for each day, "
    "a short note on rest days, and finish with 3 to 5 progression and safety tips. "
    "Respect every restriction the user gives. Keep it concise and skimmable."
)

class WorkoutPlanGenerator(BaseModel): 

    fitness_goal: Literal["Weight Loss", "Muscle Gain", "Endurance", "Flexibility", "General Fitness"] = Field(default="Weight Loss", description="The user's fitness goal.")
    fitness_level: Literal["Beginner", "Intermediate", "Advanced"] = Field(default="Beginner", description="The user's fitness level.")
    available_days: int =  Field(default=3, description="The number of days the user can work out per week.", ge=1, le=7)
    equipment_access: Literal["None", "Basic", "Advanced"] = Field(default="Basic", description="The user's equipment access.")
    specific_preferences: str | None = Field(default="", description="The user's specific preferences or restrictions.")

    def generate_plan(self, prompt:str):
               
          
        try:
            client = Groq(api_key = os.getenv("GROQ_API_KEY"))
            completion = client.chat.completions.create(
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),    
            messages=[{"role": "user", "content": prompt},
                      {"role": "system", "content": SYSTEM_PROMPT}],
            temperature=0.4,
            max_tokens=10000,
            reasoning_format="parsed",
            )       

            plan =  completion.choices[0].message.content
                 
        except groq.AuthenticationError as gae:
            raise HTTPException(status_code=401, detail="Authentication Error: Please verify your API key.")        
        except groq.NotFoundError as gnf:
            raise HTTPException(status_code=404, detail="Model Not Found: Please verify your API key and model name.")        
        except ConnectionError as e:
            raise HTTPException(status_code=503, detail="Connection Error: Please try again later.")
        except Exception as he:
            raise HTTPException(status_code=500, detail="An unexpected error occurred.")
        
        return plan.strip()

class promptBuilder():    

    def build_prompt(self,wpg:WorkoutPlanGenerator):

        prompt = f"""Create a {wpg.fitness_level} workout plan for {wpg.fitness_goal} with {wpg.available_days} days per week, considering {wpg.equipment_access} """
        
        if wpg.specific_preferences:
            prompt += f"and any specific preferences: {wpg.specific_preferences}"
                               
        instructions = """ The plan should consider the following user constraints:
                                1.The plan should be tailored to the user's fitness goal and level , number of available days and equipment access."
                                2. The plan should have  breakup for day by day plan details
                                3. The plan should consider users specific_preferences.
                                4. The plan should have warnings injuries and safety precautions.
                                5. The plan should have disclamier for assumptions  
                                6. Format the plan in a clear and organized manner, using bullet points  different colors or tables where appropriate.
                                7. for tables use striped rows and bold headers for clarity."""
             
        prompt += instructions
                
        return prompt 

