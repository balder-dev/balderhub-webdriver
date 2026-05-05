import json
from typing import Any

from balderhub.http.contrib.auth.utils.http_resource import HttpResource
from balderhub.http.contrib.auth.utils.actions import HttpAction
from balderhub.auth.lib.utils import Operation
import balderhub.webdriver.lib.scenario_features
from balderhub.auth.lib.scenario_features.client import OperationHandlingFeature


class OperationHandlingOverWebdriverFeature(OperationHandlingFeature):
    """
    Handles operation execution over a WebDriver interface.

    This class enables executing HTTP operations over a WebDriver-based control
    interface, leveraging browser automation to handle web requests. It provides
    methods to manage entering and leaving operations, which may involve making
    HTTP requests using JavaScript executed within the browser context.
    """
    #: inner feature reference to the WebDriverControlFeature instance used to execute browser operations
    webdriver = balderhub.webdriver.lib.scenario_features.WebdriverControlFeature()

    @property
    def additional_headers(self) -> dict[str, Any]:
        """
        Provides a property to provide additional headers, that should be appended to every request.

        This property retrieves a dictionary containing additional headers
        that can be used in various contexts like HTTP requests.
        """
        return {}

    def enter_operation(self, operation: Operation) -> bool:
        resource: HttpResource = operation.resource
        action: HttpAction = operation.action

        params = {"method": action.http_method}
        if self.additional_headers:
            params['headers'] = self.additional_headers

        response = self.webdriver.driver.execute_sync_script(
            f'return fetch("{resource.url}",   {json.dumps(params)})'
        )

        response_status = response['status']
        response_status_text = response['statusText']

        if response_status == 401:
            raise HttpResource.UnauthorizedError(
                f'web request returned 401 (`{response_status_text}`): `{response}`')
        if response_status == 403:
            raise HttpResource.NoPermissionError(
                f'web request returned 403 (`{response_status_text}`): `{response}`')
        if response_status == 404:
            raise HttpResource.DoesNotExistError(
                f'web request returned 404 (`{response_status_text}`): `{response}`')
        if response_status == 405:
            raise HttpResource.NotAllowedMethodError(
                f'web request returned 405 (`{response_status_text}`): `{response}`')
        if response_status != 200:
            raise HttpResource.ResourceEnterError(
                f'web request returned unexpected status code {response["status"]} (`{response_status_text}`): '
                f'`{response}`')
        return True

    def leave_operation(self, operation: Operation) -> bool:
        return True
