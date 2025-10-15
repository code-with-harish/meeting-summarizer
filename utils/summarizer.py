from typing import Dict
import json
from groq import Groq


class MeetingSummarizer:
    """Generate meeting summaries using Groq API"""
    
    def __init__(self, api_key: str):
        if not api_key:
            raise ValueError("Groq API key is required")
        
        self.client = Groq(api_key=api_key)
        self.model = "llama-3.3-70b-versatile"
        print("Using Groq API for summarization")
    
    def summarize_meeting(self, transcript: str) -> Dict[str, str]:
        """
        Analyze meeting transcript and generate structured summary
        
        Args:
            transcript: Meeting transcript text
            
        Returns:
            Dictionary containing summary, decisions, action items, and discussion points
        """
        try:
        prompt = self._create_summary_prompt(transcript)
        
        messages = [
            {
                "role": "system",
                "content": "You are an expert meeting analyst who creates clear, actionable summaries from meeting transcripts."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
        
        if self.provider == "groq":
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.3
            )
        else:  # OpenAI
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.3,
                response_format={"type": "json_object"}
            )
        
        content = response.choices[0].message.content
        
        # Try to parse as JSON, fallback to text parsing
        try:
            result = json.loads(content)
        except:
            result = self._parse_text_response(content)
        
        return {
            'summary': result.get('summary', 'No summary available'),
            'key_decisions': result.get('key_decisions', 'No key decisions identified'),
            'action_items': result.get('action_items', 'No action items identified'),
            'discussion_points': result.get('discussion_points', 'No discussion points identified')
        }
    
    def _parse_text_response(self, text: str) -> Dict[str, str]:
        """Parse non-JSON text response"""
        result = {}
        
        # Simple text parsing for Groq responses
        sections = text.split('\n\n')
        current_key = 'summary'
        current_text = []
        
        for section in sections:
            if 'summary' in section.lower():
                current_key = 'summary'
            elif 'key decisions' in section.lower() or 'decisions' in section.lower():
                if current_text:
                    result[current_key] = '\n'.join(current_text)
                    current_text = []
                current_key = 'key_decisions'
            elif 'action items' in section.lower() or 'action' in section.lower():
                if current_text:
                    result[current_key] = '\n'.join(current_text)
                    current_text = []
                current_key = 'action_items'
            elif 'discussion' in section.lower():
                if current_text:
                    result[current_key] = '\n'.join(current_text)
                    current_text = []
                current_key = 'discussion_points'
            else:
                current_text.append(section.strip())
        
        if current_text:
            result[current_key] = '\n'.join(current_text)
        
        return result
    
    def _create_summary_prompt(self, transcript: str) -> str:
        """Create an optimized prompt for meeting summarization"""
        return f"""Analyze the following meeting transcript and provide a structured analysis in JSON format.

TRANSCRIPT:
{transcript}

Please provide your analysis in the following JSON structure:
{{
    "summary": "A concise 2-3 sentence overview of the meeting's main purpose and outcomes",
    "key_decisions": "List ALL important decisions made during the meeting as bullet points starting with '-'. Each decision should be on a new line. If absolutely no decisions were made, state 'No key decisions identified.'",
    "action_items": "List ALL specific tasks, action items, and commitments as bullet points starting with '-'. Include who is responsible if mentioned. Format: '- [Task] (Owner: [Name])'. If no action items, state 'No action items identified.'",
    "discussion_points": "List ALL main topics and important points discussed as bullet points starting with '-'. Each point on a new line. Include key concerns, issues raised, and important information shared."
}}

IMPORTANT: 
- Extract EVERY decision mentioned, even small ones
- Extract EVERY task or action item mentioned, even if owner is not specified
- Extract ALL topics discussed, problems identified, and solutions proposed
- Be thorough and comprehensive
- Use bullet points (start with '-') for lists
"""
    

