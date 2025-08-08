"""
AI Service for code generation and customization using OpenAI and Anthropic
"""

import openai
import anthropic
from typing import Dict, Any, Optional, List
import json
import re
from app.core.config import settings


class AIService:
    """AI service for code generation and customization"""
    
    def __init__(self):
        # Initialize OpenAI client
        if settings.OPENAI_API_KEY:
            openai.api_key = settings.OPENAI_API_KEY
            self.openai_client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        else:
            self.openai_client = None
            
        # Initialize Anthropic client
        if settings.ANTHROPIC_API_KEY:
            self.anthropic_client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        else:
            self.anthropic_client = None
    
    async def customize_app(
        self,
        prompt: str,
        app_context: Optional[Dict[str, Any]] = None,
        additional_context: Optional[Dict[str, Any]] = None,
        model: str = "gpt-4",
        provider: str = "openai"
    ) -> Dict[str, Any]:
        """Customize app with AI assistance"""
        
        # Build context for AI
        context = self._build_context(app_context, additional_context)
        
        # Create system prompt for app customization
        system_prompt = f"""
You are an expert Frappe framework developer and system administrator. Your task is to help customize Frappe applications based on user requirements.

Context about Frappe Framework:
- Frappe is a modern, full-stack web framework written in Python and JavaScript
- It uses MariaDB/MySQL as the database
- Apps are modular and can be customized through hooks, overrides, and custom apps
- The framework follows a specific directory structure and naming conventions

Current App Context:
{json.dumps(context, indent=2)}

Your task is to:
1. Understand the user's customization request
2. Provide specific code changes and configurations
3. Explain the changes and their impact
4. Suggest best practices for Frappe development

Please provide:
- Detailed explanation of the customization
- Specific code changes with file paths
- Configuration updates if needed
- Any additional setup steps
- Best practices and recommendations
"""
        
        # Generate response
        response = await self._generate_response(
            system_prompt=system_prompt,
            user_prompt=prompt,
            model=model,
            provider=provider
        )
        
        # Parse response for code changes
        file_changes = self._extract_file_changes(response)
        
        return {
            "response": response,
            "generated_code": self._extract_code_blocks(response),
            "file_changes": file_changes,
            "tokens_used": None,  # Would be extracted from API response
            "cost": None  # Would be calculated based on tokens
        }
    
    async def generate_code(
        self,
        prompt: str,
        file_path: Optional[str] = None,
        app_context: Optional[Dict[str, Any]] = None,
        additional_context: Optional[Dict[str, Any]] = None,
        model: str = "gpt-4",
        provider: str = "openai"
    ) -> Dict[str, Any]:
        """Generate code with AI assistance"""
        
        # Build context
        context = self._build_context(app_context, additional_context)
        
        # Create system prompt for code generation
        system_prompt = f"""
You are an expert Python and JavaScript developer specializing in Frappe framework development. Your task is to generate high-quality, production-ready code.

Frappe Framework Guidelines:
- Follow Frappe's coding standards and conventions
- Use proper imports and dependencies
- Include proper error handling
- Add appropriate documentation and comments
- Follow security best practices

Current Context:
{json.dumps(context, indent=2)}

File Path: {file_path or 'New file'}

Please generate:
1. Complete, working code
2. Proper imports and dependencies
3. Error handling and validation
4. Documentation and comments
5. Any additional setup instructions
"""
        
        # Generate response
        response = await self._generate_response(
            system_prompt=system_prompt,
            user_prompt=prompt,
            model=model,
            provider=provider
        )
        
        # Parse response
        file_changes = self._extract_file_changes(response)
        
        return {
            "response": response,
            "generated_code": self._extract_code_blocks(response),
            "file_changes": file_changes,
            "tokens_used": None,
            "cost": None
        }
    
    async def optimize_code(
        self,
        code: str,
        optimization_type: str,
        app_context: Optional[Dict[str, Any]] = None,
        additional_context: Optional[Dict[str, Any]] = None,
        model: str = "gpt-4",
        provider: str = "openai"
    ) -> Dict[str, Any]:
        """Optimize code with AI assistance"""
        
        # Build context
        context = self._build_context(app_context, additional_context)
        
        # Create system prompt for code optimization
        optimization_guidelines = {
            "performance": "Focus on improving execution speed, reducing memory usage, and optimizing database queries",
            "security": "Focus on security vulnerabilities, input validation, SQL injection prevention, and authentication",
            "readability": "Focus on code clarity, proper naming, documentation, and following coding standards"
        }
        
        system_prompt = f"""
You are an expert code optimizer specializing in Frappe framework development. Your task is to optimize the provided code for {optimization_type}.

Optimization Guidelines for {optimization_type}:
{optimization_guidelines.get(optimization_type, "General optimization")}

Frappe Framework Considerations:
- Maintain compatibility with Frappe's architecture
- Follow Frappe's coding standards
- Ensure proper error handling
- Consider database performance for Frappe apps

Current Context:
{json.dumps(context, indent=2)}

Please provide:
1. Optimized version of the code
2. Explanation of the optimizations made
3. Performance improvements (if applicable)
4. Security considerations (if applicable)
5. Best practices recommendations
"""
        
        # Generate response
        response = await self._generate_response(
            system_prompt=system_prompt,
            user_prompt=f"Original code:\n{code}\n\nPlease optimize this code for {optimization_type}.",
            model=model,
            provider=provider
        )
        
        # Parse response
        file_changes = self._extract_file_changes(response)
        
        return {
            "response": response,
            "optimized_code": self._extract_code_blocks(response),
            "file_changes": file_changes,
            "tokens_used": None,
            "cost": None
        }
    
    async def _generate_response(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str,
        provider: str
    ) -> str:
        """Generate response from AI provider"""
        
        if provider == "openai" and self.openai_client:
            try:
                response = await self.openai_client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    max_tokens=4000,
                    temperature=0.3
                )
                return response.choices[0].message.content
            except Exception as e:
                raise Exception(f"OpenAI API error: {str(e)}")
        
        elif provider == "anthropic" and self.anthropic_client:
            try:
                response = await self.anthropic_client.messages.create(
                    model=model,
                    max_tokens=4000,
                    temperature=0.3,
                    system=system_prompt,
                    messages=[
                        {"role": "user", "content": user_prompt}
                    ]
                )
                return response.content[0].text
            except Exception as e:
                raise Exception(f"Anthropic API error: {str(e)}")
        
        else:
            raise Exception(f"AI provider {provider} not available or not configured")
    
    def _build_context(
        self,
        app_context: Optional[Dict[str, Any]] = None,
        additional_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Build context for AI requests"""
        context = {
            "frappe_version": "latest",
            "python_version": "3.9+",
            "database": "MariaDB/MySQL",
            "framework": "Frappe Framework"
        }
        
        if app_context:
            context.update(app_context)
        
        if additional_context:
            context.update(additional_context)
        
        return context
    
    def _extract_code_blocks(self, response: str) -> str:
        """Extract code blocks from AI response"""
        code_blocks = re.findall(r'```(?:python|javascript|js|html|css|json)?\n(.*?)```', response, re.DOTALL)
        return '\n\n'.join(code_blocks) if code_blocks else response
    
    def _extract_file_changes(self, response: str) -> List[Dict[str, Any]]:
        """Extract file changes from AI response"""
        # This is a simplified version - in practice, you'd want more sophisticated parsing
        file_changes = []
        
        # Look for file path patterns
        file_patterns = re.findall(r'File: ([^\n]+)', response)
        for file_path in file_patterns:
            file_changes.append({
                "file_path": file_path.strip(),
                "action": "modify",
                "content": "Generated content would be here"
            })
        
        return file_changes
