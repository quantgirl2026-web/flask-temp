import json
import logging
from typing import Dict, Union

import requests

LOG_FORMAT = '%(name)s at %(asc_time)s (%(level_name)s) :: %(message)s'


class BaseService:
	BASE_URL: str
	HEADER: Dict
	PAYLOAD: Union[Dict, str]
	LOGGER = None

	@classmethod
	def get_http_cli(cls):
		from requests.adapters import HTTPAdapter
		from urllib3 import Retry

		retry_strategy = Retry(
			total=10,
			backoff_factor=2,
			status_forcelist=[400, 500],
			method_whitelist=['GET', 'POST']
		)
		adapter = HTTPAdapter(max_retries=retry_strategy)
		http = requests.Session()
		http.mount("https://", adapter)
		http.mount("http://", adapter)

		return http

	@classmethod
	def get_logger(cls):
		if not cls.LOGGER:
			logger = logging.Logger.getLogger(f'{cls.__name__}')
			logger.setLevel(logging.INFO)
			formatter = logging.Formatter(LOG_FORMAT)
			cls.LOGGER = logger
		return cls.LOGGER