"""
Web Development Agent - Specialized for web dev tasks, code generation, and optimization.
"""

import os
import json
import logging
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from base_agent import BaseAgent, AgentResult

class WebAgent(BaseAgent):
    """
    Web Development Agent - Specialized for web dev tasks, code generation, and optimization.
    """

    AGENT_NAME = "web"
    SPECIALIZATION = "web"
    REQUIRED_API_KEYS = ["GROQ_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"]

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.logger = logging.getLogger(f"agent.{self.AGENT_NAME}")
        self.memory_dir = self.memory_dir / "web"
        self.memory_dir.mkdir(exist_ok=True)

    async def run(self, task: str = "analyze") -> AgentResult:
        """
        Perform web development tasks.
        task options: 'analyze', 'optimize', 'generate', 'review'
        """
        try:
            self.logger.info(f"WebAgent starting: task={task}")

            if task == "analyze":
                return await self._analyze_website()
            elif task == "optimize":
                return await self._optimize_website()
            elif task == "generate":
                return await self._generate_website()
            elif task == "review":
                return await self._review_website()
            else:
                return AgentResult.error_result(self.AGENT_NAME, f"Unknown task: {task}")

        except Exception as e:
            self.logger.exception("WebAgent failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    async def _analyze_website(self) -> AgentResult:
        """Analyze current website for improvements."""
        try:
            # Load current website
            website_path = self.repo_path / "index.html"
            if not website_path.exists():
                return AgentResult.error_result(self.AGENT_NAME, "No website found")

            content = website_path.read_text(encoding="utf-8")
            analysis = f"# Website Analysis\n\nCurrent state: {website_path.name}\n\nKey elements:\n- {len(content.split('<body>')[0].split('</html>')[0].split('>')[1:])}\n\nRecommendations:\n- Implement responsive design\n- Optimize image loading\n- Add accessibility features"

            # Save to memory
            memory_file = self._save_to_memory(
                f"web_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                analysis
            )

            # Send to Telegram
            telegram_text = f"💻 *Web Analysis*\n\n{analysis[:500]}..."
            self._send_to_telegram(telegram_text)

            return AgentResult.success_result(self.AGENT_NAME, {
                "task": "analyze",
                "analysis": analysis,
                "memory_file": memory_file.name
            })

        except Exception as e:
            self.logger.exception("WebAgent analyze failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    async def _optimize_website(self) -> AgentResult:
        """Optimize website performance."""
        try:
            # Generate optimization suggestions
            suggestions = [
                "Implement lazy loading for images",
                "Minify CSS and JavaScript files",
                "Enable browser caching",
                "Use modern CSS frameworks",
                "Add responsive meta tags",
                "Optimize font loading",
                "Implement accessibility standards"
            ]

            analysis = f"# Website Optimization\n\nRecommendations:\n"
            for i, suggestion in enumerate(suggestions, 1):
                analysis += f"{i}. {suggestion}\n"

            # Save to memory
            memory_file = self._save_to_memory(
                f"web_optimization_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                analysis
            )

            # Send to Telegram
            telegram_text = f"⚡ *Website Optimization*\n\n{analysis[:500]}..."
            self._send_to_telegram(telegram_text)

            return AgentResult.success_result(self.AGENT_NAME, {
                "task": "optimize",
                "suggestions": suggestions,
                "memory_file": memory_file.name
            })

        except Exception as e:
            self.logger.exception("WebAgent optimize failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    async def _generate_website(self) -> AgentResult:
        """Generate new website content."""
        try:
            # Use Claude Code to generate content
            prompt = "Generate a modern, responsive landing page for a coffee shop website. Include:"
            prompt += "\n- Hero section with call-to-action"
            prompt += "\n- Features section with icons"
            prompt += "\n- Testimonials section"
            prompt += "\n- Contact form"
            prompt += "\n- Mobile-first design"

            # Run Claude Code
            result = await self._run_claude_code(prompt)
            if "error" in result:
                return AgentResult.error_result(self.AGENT_NAME, result)

            # Save generated content
            generated_content = result.split("```html")[1].split("```")[0] if "```html" in result else result
            website_path = self.repo_path / "index.html"
            website_path.write_text(generated_content, encoding="utf-8")

            # Send to Telegram
            telegram_text = f"✨ *New Website Generated*\n\n{generated_content[:500]}..."
            self._send_to_telegram(telegram_text)

            return AgentResult.success_result(self.AGENT_NAME, {
                "task": "generate",
                "generated_content": generated_content[:1000],
                "memory_file": f"generated_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            })

        except Exception as e:
            self.logger.exception("WebAgent generate failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    async def _review_website(self) -> AgentResult:
        """Review website code for quality."""
        try:
            # Load website content
            website_path = self.repo_path / "index.html"
            content = website_path.read_text(encoding="utf-8")

            # Basic quality check
            quality_check = {
                "valid_html": "Yes" if "<html>" in content and "</html>" in content else "No",
                "css_linked": "Yes" if "<link" in content and "stylesheet" in content else "No",
                "js_linked": "Yes" if "<script" in content else "No",
                "mobile_friendly": "Yes" if "viewport" in content else "No",
                "accessibility": "Partial" if "alt" in content else "Missing"
            }

            analysis = "# Website Quality Review\n\n" + \
                      "## Quality Metrics\n" + \
                      "\n".join([f"- {k}: {v}" for k, v in quality_check.items()]) + \
                      "\n\nRecommendations:\n" + \
                      "\n".join(["- Add semantic HTML elements", "- Implement ARIA attributes", "- Add alt text to all images"])

            # Save to memory
            memory_file = self._save_to_memory(
                f"web_review_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                analysis
            )

            # Send to Telegram
            telegram_text = f"🔍 *Website Review*\n\n{analysis[:500]}..."
            self._send_to_telegram(telegram_text)

            return AgentResult.success_result(self.AGENT_NAME, {
                "task": "review",
                "quality_check": quality_check,
                "memory_file": memory_file.name
            })

        except Exception as e:
            self.logger.exception("WebAgent review failed")
            return AgentResult.error_result(self.AGENT_NAME, str(e))

    def _run_claude_code(self, prompt: str) -> str:
        """Run Claude Code with given prompt."""
        import subprocess
        try:
            cmd = [
                "claude", "-p", prompt,
                "--dangerously-skip-permissions"
            ]
            result = subprocess.run(
                cmd,
                cwd=self.repo_path,
                capture_output=True, text=True, timeout=120
            )
            return result.stdout
        except Exception as e:
            return f"Error running Claude: {str(e)}"