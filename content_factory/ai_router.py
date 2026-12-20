"""
Multi-AI Router for AI Flow Lab Content Factory.
Orchestrates Gemini, Claude, Groq, GPT with automatic fallback.
Zero-cost, free-tier compatible.
"""

import os
import logging
import asyncio
from typing import Dict, Any, Optional, List, Callable
from enum import Enum
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("content_factory.ai_router")


class AIModel(Enum):
    GEMINI = "gemini"
    CLAUDE = "claude"
    GROQ = "groq"
    GPT = "gpt"


@dataclass
class AIResponse:
    success: bool
    content: str = ""
    model_used: Optional[AIModel] = None
    error: Optional[str] = None


class AIRouter:
    """
    Multi-AI Router with automatic fallback.
    Role separation:
    - Gemini: Trend analysis & scriptwriting (deep storytelling for US/AU)
    - Claude: Anti-template controller (removes AI slop, strengthens hooks, visual scenes)
    - Groq/GPT: Viral SEO titles, hashtags, affiliate posts
    """

    def __init__(self):
        self.gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.claude_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
        self.claude_base = os.getenv("ANTHROPIC_BASE_URL", "https://api.anthropic.com").strip()
        self.groq_key = os.getenv("GROQ_API_KEY", "").strip()
        self.openai_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.openai_base = os.getenv("OPENAI_BASE_URL", "https://api.openai.com").strip()

        # Model preferences for each role
        self.role_models = {
            "trend_analysis": [AIModel.GEMINI, AIModel.CLAUDE, AIModel.GROQ, AIModel.GPT],
            "scriptwriting": [AIModel.GEMINI, AIModel.CLAUDE, AIModel.GROQ],
            "anti_template": [AIModel.CLAUDE, AIModel.GEMINI, AIModel.GROQ],
            "viral_metadata": [AIModel.GROQ, AIModel.GPT, AIModel.GEMINI, AIModel.CLAUDE],
            "affiliate_posts": [AIModel.GPT, AIModel.GROQ, AIModel.GEMINI],
        }

        # Initialize clients lazily
        self._gemini_client = None
        self._claude_client = None
        self._groq_client = None
        self._openai_client = None

    # ─────────────────────────────────────────────────────────────────────────────
    # Lazy Client Initialization
    # ─────────────────────────────────────────────────────────────────────────────

    def _get_gemini_client(self):
        if self._gemini_client is None and self.gemini_key:
            try:
                from google import genai
                self._gemini_client = genai.Client(api_key=self.gemini_key)
            except Exception as e:
                logger.warning(f"Gemini client init failed: {e}")
        return self._gemini_client

    def _get_claude_client(self):
        if self._claude_client is None and self.claude_key:
            try:
                import anthropic
                self._claude_client = anthropic.Anthropic(
                    api_key=self.claude_key,
                    base_url=self.claude_base
                )
            except Exception as e:
                logger.warning(f"Claude client init failed: {e}")
        return self._claude_client

    def _get_groq_client(self):
        if self._groq_client is None and self.groq_key:
            try:
                import httpx
                from groq import Groq
                self._groq_client = Groq(api_key=self.groq_key, http_client=httpx.Client())
            except Exception as e:
                logger.warning(f"Groq client init failed: {e}")
        return self._groq_client

    def _get_openai_client(self):
        if self._openai_client is None and self.openai_key:
            try:
                from openai import OpenAI
                self._openai_client = OpenAI(
                    api_key=self.openai_key,
                    base_url=self.openai_base
                )
            except Exception as e:
                logger.warning(f"OpenAI client init failed: {e}")
        return self._openai_client

    # ─────────────────────────────────────────────────────────────────────────────
    # Core Model Calls
    # ─────────────────────────────────────────────────────────────────────────────

    async def _call_gemini(self, prompt: str, system: str = "", temperature: float = 0.7,
                          max_tokens: int = 4000) -> AIResponse:
        client = self._get_gemini_client()
        if not client:
            return AIResponse(success=False, error="Gemini client not available")
        try:
            from google.genai import types
            models_to_try = []
            try:
                for m in client.models.list():
                    name = getattr(m, "name", "").replace("models/", "")
                    methods = getattr(m, "supported_generation_methods", []) or []
                    if "flash" in name and "lite" not in name and (not methods or "generateContent" in methods):
                        models_to_try.append(name)
                for m in client.models.list():
                    name = getattr(m, "name", "").replace("models/", "")
                    if "flash" in name and name not in models_to_try:
                        models_to_try.append(name)
            except Exception:
                pass
            if not models_to_try:
                models_to_try = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-flash-latest"]
            last_err = ""
            for model_name in models_to_try[:5]:
                try:
                    response = await asyncio.to_thread(
                        client.models.generate_content,
                        model=model_name,
                        contents=[{"role": "user", "parts": [{"text": f"{system}\n\n{prompt}"}]}],
                        config=types.GenerateContentConfig(temperature=temperature, max_output_tokens=max_tokens),
                    )
                    content = response.text if response.text else ""
                    if content.strip():
                        return AIResponse(success=True, content=content, model_used=AIModel.GEMINI)
                except Exception as inner_e:
                    last_err = str(inner_e)
                    continue
            return AIResponse(success=False, error=last_err or "No working Gemini model found")
        except Exception as e:
            logger.error(f"Gemini call failed: {e}")
            return AIResponse(success=False, error=str(e))

    async def _call_claude(self, prompt: str, system: str = "", temperature: float = 0.7,
                          max_tokens: int = 4000) -> AIResponse:
        """Call Anthropic Claude."""
        client = self._get_claude_client()
        if not client:
            return AIResponse(success=False, error="Claude client not available (no key or init failed)")

        try:
            response = await asyncio.to_thread(
                client.messages.create,
                model="claude-3-5-sonnet-20241022",
                max_tokens=max_tokens,
                temperature=temperature,
                system=system,
                messages=[{"role": "user", "content": prompt}]
            )
            content = response.content[0].text if response.content else ""
            if not content.strip():
                return AIResponse(success=False, error="Claude returned empty content")
            return AIResponse(success=True, content=content, model_used=AIModel.CLAUDE)
        except Exception as e:
            logger.error(f"Claude call failed: {e}")
            return AIResponse(success=False, error=str(e))

    async def _call_groq(self, prompt: str, system: str = "", temperature: float = 0.7,
                        max_tokens: int = 4000) -> AIResponse:
        client = self._get_groq_client()
        if not client:
            return AIResponse(success=False, error="Groq client not available")
        try:
            models_to_try = []
            try:
                for m in client.models.list().data:
                    mid = getattr(m, "id", "")
                    if any(k in mid for k in ("llama", "qwen", "gpt-oss", "gemma")) and "guard" not in mid and "whisper" not in mid:
                        models_to_try.append(mid)
            except Exception:
                pass
            if not models_to_try:
                models_to_try = ["llama-3.1-8b-instant", "openai/gpt-oss-120b", "qwen-qwq-32b"]
            last_err = ""
            for model_name in models_to_try[:5]:
                try:
                    response = await asyncio.to_thread(
                        client.chat.completions.create,
                        model=model_name,
                        messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
                        temperature=temperature,
                        max_tokens=max_tokens
                    )
                    content = response.choices[0].message.content
                    if content and content.strip():
                        return AIResponse(success=True, content=content.strip(), model_used=AIModel.GROQ)
                except Exception as inner_e:
                    last_err = str(inner_e)
                    continue
            return AIResponse(success=False, error=last_err or "No working Groq model found")
        except Exception as e:
            logger.error(f"Groq call failed: {e}")
            return AIResponse(success=False, error=str(e))

    async def _call_gpt(self, prompt: str, system: str = "", temperature: float = 0.7,
                       max_tokens: int = 4000) -> AIResponse:
        """Call OpenAI GPT (or compatible)."""
        client = self._get_openai_client()
        if not client:
            return AIResponse(success=False, error="GPT client not available (no key or init failed)")

        try:
            response = await asyncio.to_thread(
                client.chat.completions.create,
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            content = response.choices[0].message.content
            if not content or not content.strip():
                return AIResponse(success=False, error="GPT returned empty content")
            return AIResponse(success=True, content=content.strip(), model_used=AIModel.GPT)
        except Exception as e:
            logger.error(f"GPT call failed: {e}")
            return AIResponse(success=False, error=str(e))

    # ─────────────────────────────────────────────────────────────────────────────
    # Role-Based Dispatch with Fallback
    # ─────────────────────────────────────────────────────────────────────────────

    async def generate(self, role: str, prompt: str, system: str = "",
                      temperature: float = 0.7, max_tokens: int = 4000) -> AIResponse:
        """
        Generate content using the best model for the role with automatic fallback.

        Roles:
        - trend_analysis: Deep trend analysis & storytelling (Gemini primary)
        - scriptwriting: Viral scripts with hooks & storytelling (Gemini primary)
        - anti_template: Remove AI slop, strengthen hooks, visual scenes (Claude primary)
        - viral_metadata: SEO titles, hashtags, descriptions (Groq/GPT primary)
        - affiliate_posts: Affiliate posts with partner links (GPT primary)
        """
        models = self.role_models.get(role, [AIModel.GROQ, AIModel.GPT, AIModel.GEMINI, AIModel.CLAUDE])

        call_methods = {
            AIModel.GEMINI: self._call_gemini,
            AIModel.CLAUDE: self._call_claude,
            AIModel.GROQ: self._call_groq,
            AIModel.GPT: self._call_gpt,
        }

        last_error = None
        for model in models:
            method = call_methods.get(model)
            if not method:
                continue

            logger.info(f"Trying {model.value} for role '{role}'...")
            result = await method(prompt, system, temperature, max_tokens)

            if result.success:
                logger.info(f"✅ Success with {model.value} for role '{role}'")
                return result
            else:
                last_error = result.error
                logger.warning(f"❌ {model.value} failed for role '{role}': {last_error}")
                continue

        # All models failed
        return AIResponse(success=False, error=f"All models failed for role '{role}'. Last error: {last_error}")

    # ─────────────────────────────────────────────────────────────────────────────
    # Specialized Pipeline Methods
    # ─────────────────────────────────────────────────────────────────────────────

    async def analyze_trends(self, topic: str, region: str = "US/AU") -> AIResponse:
        """Analyze trends with deep storytelling for US/AU audiences."""
        system = (
            "You are a senior AI trend analyst for AI Flow Lab. "
            "Analyze trends for US and Australian audiences with deep storytelling. "
            "Provide actionable insights, not generic fluff. "
            "Focus on: emerging tools, viral patterns, audience psychology, monetization angles."
        )
        prompt = f"Analyze current trends for: {topic}. Region focus: {region}. "
        prompt += "Give 3 specific trends with data points, viral potential score (1-10), and content angles."
        return await self.generate("trend_analysis", prompt, system, temperature=0.6)

    async def write_script(self, idea: str, platform: str = "reels", duration_sec: int = 30) -> AIResponse:
        """Write viral script with strong hook and storytelling."""
        system = (
            f"You are a viral {platform} scriptwriter for AI Flow Lab (@aiflowlab101). "
            "Write scripts with: 1) Killer hook in first 2 seconds, "
            "2) Story-driven middle with specific examples, "
            "3) Clear CTA. Audience: US/AU tech-savvy creators. "
            "No generic AI slop. Every sentence must earn its keep."
        )
        prompt = f"Write a {duration_sec}-second {platform} script about: {idea}. "
        prompt += "Format: [0-2s: HOOK] [2-25s: STORY/DEMO] [25-30s: CTA]. "
        prompt += "Include visual scene descriptions in [BRACKETS]."
        return await self.generate("scriptwriting", prompt, system, temperature=0.8)

    async def anti_template_pass(self, content: str, content_type: str = "script") -> AIResponse:
        """Claude removes AI slop, strengthens hooks, adds visual specificity."""
        system = (
            "You are the Anti-Template Controller for AI Flow Lab. "
            "Your job: ELIMINATE generic AI language. "
            "BANNED phrases: 'In today's video', 'Welcome back', 'Let's dive in', "
            "'Game-changer', 'Revolutionary', 'Unlock the power', 'Master the art', "
            "'In this video we'll explore', 'Don't forget to subscribe'. "
            "REQUIREMENTS: 1) Hook must be specific & visual, 2) Every claim needs proof/example, "
            "3) Visual scenes in [BRACKETS] must be production-ready, 4) CTA must be low-friction."
        )
        prompt = f"Anti-template pass on this {content_type}:\n\n{content}\n\n"
        prompt += "Return ONLY the cleaned, anti-slop version with visual brackets."
        return await self.generate("anti_template", prompt, system, temperature=0.3)

    async def generate_viral_metadata(self, script: str, platform: str) -> AIResponse:
        """Generate SEO titles, hashtags, descriptions for platform."""
        system = (
            f"You are a viral metadata optimizer for {platform}. "
            "Generate: 1) Click-worthy title (<=100 chars YT, <=150 IG/TikTok), "
            "2) 15-30 strategic hashtags (mix broad/niche/branded), "
            "3) Description with first 3 lines hook + keywords + CTA + affiliate disclaimer. "
            "Optimize for search + suggested videos. No fluff."
        )
        prompt = f"Script:\n{script}\n\nPlatform: {platform}\n\n"
        prompt += "Return JSON: {\"title\": \"\", \"hashtags\": [], \"description\": \"\"}"
        return await self.generate("viral_metadata", prompt, system, temperature=0.5)

    async def generate_affiliate_post(self, tool_name: str, tool_url: str,
                                     script: str, platform: str) -> AIResponse:
        """Generate affiliate post with partner link."""
        system = (
            f"You write high-converting affiliate posts for {platform}. "
            "Style: Personal recommendation, not sales pitch. "
            "Structure: Personal pain point -> Discovery -> Result -> Soft CTA with link. "
            "Must include FTC disclaimer: '#ad' or 'Affiliate link'. "
            "Audience trusts authenticity over hype."
        )
        prompt = f"Tool: {tool_name} ({tool_url})\nScript context: {script}\n\n"
        prompt += f"Write {platform} post with natural affiliate integration."
        return await self.generate("affiliate_posts", prompt, system, temperature=0.6)


# Global router instance
_router: Optional[AIRouter] = None


def get_router() -> AIRouter:
    """Get singleton router instance."""
    global _router
    if _router is None:
        _router = AIRouter()
    return _router


# ─────────────────────────────────────────────────────────────────────────────
# Affiliate Integration
# ─────────────────────────────────────────────────────────────────────────────

def get_affiliate_manager():
    """Get affiliate manager instance."""
    try:
        from content_factory.affiliate_manager import get_affiliate_manager as _get_mgr
        return _get_mgr()
    except Exception as e:
        logger.warning(f"Affiliate manager not available: {e}")
        return None


async def generate_affiliate_enhanced_post(tool_name: str, topic: str, platform: str) -> Dict[str, Any]:
    """
    Generate a complete affiliate-enhanced post with auto-selected link.

    This replaces the manual generate_affiliate_post by automatically
    finding the best affiliate link for the topic.
    """
    router = get_router()
    affiliate_mgr = get_affiliate_manager()

    if not affiliate_mgr:
        return {"success": False, "error": "Affiliate manager not available"}

    # Find best tool for topic (or use specified tool_name)
    tool = None
    if tool_name and tool_name.lower() != "auto":
        # Try to find specific tool
        all_tools = affiliate_mgr.get_all_tools_list()
        for t in all_tools:
            if t["name"].lower() == tool_name.lower():
                # Found it, create a temporary tool object
                from content_factory.affiliate_manager import AffiliateTool
                tool = AffiliateTool(
                    name=t["name"],
                    category=t["category"],
                    url=t["url"].split("?")[0],  # Base URL
                    ref_param="",  # Will be reconstructed
                    promo_code=t["promo_code"],
                    commission=t["commission"],
                    cookie_days=0,
                    tags=[],
                    description=t["description"],
                    best_for=[],
                    priority=t["priority"]
                )
                # Reconstruct full URL from saved
                tool.url = t["url"]
                break

    if not tool:
        # Auto-select best tool for topic
        tool = affiliate_mgr.find_best_tool(topic)

    if not tool:
        return {"success": False, "error": "No affiliate tool found for topic"}

    # Generate script first
    script_result = await router.write_script(topic, platform=platform, duration_sec=30)
    if not script_result.success:
        return {"success": False, "error": f"Script generation failed: {script_result.error}"}

    script = script_result.content

    # Anti-template pass
    anti_result = await router.anti_template_pass(script, "script")
    if anti_result.success:
        script = anti_result.content

    # Generate affiliate post with the tool
    platform_enum = {
        "reels": "instagram_reels",
        "shorts": "youtube_shorts",
        "tiktok": "tiktok",
        "telegram": "telegram_channel"
    }.get(platform.lower(), "reels")

    from content_factory.affiliate_manager import Platform
    platform_enum = Platform(platform_enum)

    affiliate_result = await router.generate_affiliate_post(
        tool_name=tool.name,
        tool_url=tool.full_url,
        script=script,
        platform=platform
    )

    if not affiliate_result.success:
        return {"success": False, "error": f"Affiliate post generation failed: {affiliate_result.error}"}

    # Inject affiliate link into post
    final_content = affiliate_mgr.inject_into_content(
        affiliate_result.content,
        topic,
        platform_enum
    )

    return {
        "success": True,
        "content": final_content,
        "tool_used": tool.name,
        "tool_url": tool.full_url,
        "promo_code": tool.promo_code,
        "script": script,
        "model": affiliate_result.model,
        "platform": platform
    }


# Convenience function for direct use
async def auto_affiliate_post(topic: str, platform: str = "reels") -> Dict[str, Any]:
    """Generate affiliate post with auto-selected tool for topic."""
    return await generate_affiliate_enhanced_post("auto", topic, platform)


# Convenience functions for content_factory/__init__.py integration
async def generate_trend_analysis(topic: str) -> Dict[str, Any]:
    router = get_router()
    result = await router.analyze_trends(topic)
    return {"success": result.success, "content": result.content, "model": result.model_used.value if result.model_used else None, "error": result.error}


async def generate_script(idea: str, platform: str = "reels") -> Dict[str, Any]:
    router = get_router()
    result = await router.write_script(idea, platform)
    return {"success": result.success, "content": result.content, "model": result.model_used.value if result.model_used else None, "error": result.error}


async def anti_template_pass(content: str, content_type: str = "script") -> Dict[str, Any]:
    router = get_router()
    result = await router.anti_template_pass(content, content_type)
    return {"success": result.success, "content": result.content, "model": result.model_used.value if result.model_used else None, "error": result.error}


async def generate_viral_metadata(script: str, platform: str) -> Dict[str, Any]:
    router = get_router()
    result = await router.generate_viral_metadata(script, platform)
    return {"success": result.success, "content": result.content, "model": result.model_used.value if result.model_used else None, "error": result.error}


async def generate_affiliate_post(tool_name: str, tool_url: str, script: str, platform: str) -> Dict[str, Any]:
    router = get_router()
    result = await router.generate_affiliate_post(tool_name, tool_url, script, platform)
    return {"success": result.success, "content": result.content, "model": result.model_used.value if result.model_used else None, "error": result.error}


if __name__ == "__main__":
    import sys
    async def test():
        router = get_router()
        print("Testing AI Router...")
        print(f"Gemini key: {'✓' if router.gemini_key else '✗'}")
        print(f"Claude key: {'✓' if router.claude_key else '✗'}")
        print(f"Groq key: {'✓' if router.groq_key else '✗'}")
        print(f"OpenAI key: {'✓' if router.openai_key else '✗'}")

        # Quick test if any key available
        if any([router.gemini_key, router.claude_key, router.groq_key, router.openai_key]):
            result = await router.generate("viral_metadata", "Test prompt", "Test system")
            print(f"Test result: {result.success} - {result.model_used}")
        else:
            print("No API keys configured - add to .env")

    asyncio.run(test())


