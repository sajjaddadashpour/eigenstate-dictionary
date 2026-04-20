"""
EigenstateDictionaryClient — Tier 2 SDK client for the live dictionary API.

Connects to the eigenstate-dictionary web service to submit new words, query
the community dictionary, and flag entries for QA review.

All write operations require an API key.  Read-only lookup is available
via the free Tier 1 offline SDK (no key needed).

Usage::

    from eigenstate_dictionary import EigenstateDictionaryClient

    client = EigenstateDictionaryClient(api_key="eig_...")
    result = client.submit_word(
        word="sonder",
        definition="The sudden awareness that each bystander has a life as complex as one's own.",
        creator_name="Jane Doe",
        creator_email="jane@example.com",
    )
    print(result["eigenstate_coordinates"])
"""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Dict, List, Optional

DEFAULT_API_URL = "https://eigenstate-dictionary.com"


class EigenstateDictionaryError(Exception):
    """Raised when the API returns a non-2xx response."""
    def __init__(self, status: int, detail: str):
        super().__init__(f"HTTP {status}: {detail}")
        self.status = status
        self.detail = detail


class EigenstateDictionaryClient:
    """
    Tier 2 client for the live eigenstate-dictionary API.

    Args:
        api_key: API key starting with ``eig_``.  Required for write operations.
        base_url: Override the default API base URL (useful for self-hosted
                  deployments or local development).
        timeout: HTTP request timeout in seconds (default 30).
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_API_URL,
        timeout: int = 30,
    ):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def _request(self, method: str, path: str, body: Optional[Dict] = None, params: Optional[Dict] = None) -> Dict:
        url = self.base_url + path
        if params:
            url = url + "?" + urllib.parse.urlencode(params)
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, headers=self._headers(), method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as exc:
            try:
                detail = json.loads(exc.read()).get("detail", exc.reason)
            except Exception:
                detail = exc.reason
            raise EigenstateDictionaryError(exc.code, detail) from exc

    def _get(self, path: str, params: Optional[Dict] = None) -> Dict:
        return self._request("GET", path, params=params)

    def _post(self, path: str, body: Dict) -> Dict:
        return self._request("POST", path, body=body)

    def _patch(self, path: str, body: Dict) -> Dict:
        return self._request("PATCH", path, body=body)

    # ------------------------------------------------------------------
    # Read operations (Tier 1 equivalent, live data)
    # ------------------------------------------------------------------

    def get_word(self, word: str) -> Dict:
        """
        Look up a word in the live dictionary.

        Returns the canonical eigenstate coordinate as stored in the database.
        Falls back to the offline algorithm when the word is unknown.

        Args:
            word: The English word (or conlang token) to look up.

        Returns:
            Coordinate dict with ``word``, ``stacking_depth``, ``reflection_angle``,
            ``interference_pattern``, ``eigenenergy``, ``cache_hit``.
        """
        return self._get("/api/word", params={"word": word})

    def list_words(self, limit: int = 200, offset: int = 0) -> List[Dict]:
        """
        Return a paginated slice of the seeded pilot dictionary.

        Args:
            limit:  Results per page (1–1000, default 200).
            offset: Pagination offset.

        Returns:
            List of coordinate dicts.
        """
        return self._get("/api/words", params={"limit": limit, "offset": offset})

    def list_user_created(
        self,
        limit: int = 50,
        offset: int = 0,
        language: Optional[str] = None,
    ) -> List[Dict]:
        """
        Return community-submitted words from the Alive Dictionary.

        Args:
            limit:    Results per page (default 50).
            offset:   Pagination offset.
            language: Filter by language code (e.g. ``"en"``, ``"eo"``).

        Returns:
            List of alive-word dicts with creator attribution.
        """
        params: Dict = {"limit": limit, "offset": offset}
        if language:
            params["language"] = language
        return self._get("/api/words/user-created", params=params)

    # ------------------------------------------------------------------
    # Tier 2 write operations
    # ------------------------------------------------------------------

    def submit_word(
        self,
        word: str,
        definition: str,
        creator_name: str,
        creator_email: str,
        context: Optional[str] = None,
        pos: Optional[str] = None,
        language: str = "en",
        tier: str = "free",
    ) -> Dict:
        """
        Submit a new word to the Alive Dictionary.

        Eigenstate coordinates are derived automatically from the definition.
        The word is published immediately with creator attribution.

        Rate limits (per email per day):
            - ``free``:       5 words/day
            - ``pro``:      100 words/day
            - ``enterprise``: 500 words/day

        Args:
            word:          The word or token to add.
            definition:    Oxford-style definition (min 10 characters).
            creator_name:  Your display name for the attribution line.
            creator_email: Your email (used for rate-limit tracking, not published).
            context:       Optional context sentence to improve coordinate accuracy.
            pos:           Part of speech: ``"noun"``, ``"verb"``, ``"adjective"``, etc.
            language:      Language code (default ``"en"``). Supports ``"eo"``
                           (Esperanto), ``"toki-pona"``, ``"fingilish"``.
            tier:          Submission tier — ``"free"``, ``"pro"``, or ``"enterprise"``.

        Returns:
            Dict with ``status``, ``word``, ``eigenstate_coordinates``,
            ``attribution``, ``daily_remaining``.
        """
        return self._post("/api/words/submit", {
            "word": word,
            "oxford_definition": definition,
            "creator_name": creator_name,
            "creator_email": creator_email,
            "context": context,
            "pos": pos,
            "language": language,
            "tier": tier,
        })

    def submit_batch(
        self,
        words: List[Dict],
        creator_name: str,
        creator_email: str,
        language: str = "en",
        tier: str = "free",
    ) -> Dict:
        """
        Submit multiple words in a single request.

        Each item in ``words`` must have ``word`` and ``oxford_definition``.
        Optional per-word fields: ``context``, ``pos``.

        Args:
            words:         List of word dicts.
            creator_name:  Creator display name.
            creator_email: Creator email for rate-limit tracking.
            language:      Language code for all words in the batch.
            tier:          Submission tier.

        Returns:
            Batch result dict with per-word statuses.
        """
        return self._post("/api/words/submit/batch", {
            "words": words,
            "creator_name": creator_name,
            "creator_email": creator_email,
            "language": language,
            "tier": tier,
        })

    def flag_word(
        self,
        word: str,
        reason: str,
        reporter_email: str,
    ) -> Dict:
        """
        Community-flag a word for QA review.

        Each (reporter_email, word) pair can only submit one flag; duplicates
        return HTTP 409.

        Args:
            word:           The word to flag.
            reason:         Human-readable reason for the flag.
            reporter_email: Your email (rate-limit: one flag per word per account).

        Returns:
            Dict with ``status`` and ``flag_count``.
        """
        return self._post(f"/api/words/{word}/flag", {
            "reason": reason,
            "reporter_email": reporter_email,
        })

    def health(self) -> Dict:
        """Check API health. Does not require authentication."""
        req = urllib.request.Request(self.base_url + "/api/health", method="GET")
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read())
