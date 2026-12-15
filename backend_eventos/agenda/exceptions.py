from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return Response({'detail': 'Error interno del servidor.'}, status=500)
    if response.status_code == status.HTTP_400_BAD_REQUEST:
        data = response.data
        if isinstance(data, dict):
            response.data = {str(k): (v if isinstance(v, list) else [str(v)]) for k, v in data.items()}
        else: response.data = {'detail': str(data)}
    elif response.status_code in (401,403,404,409):
        if isinstance(response.data, dict) and 'detail' in response.data:
            response.data = {'detail': str(response.data['detail'])}
        else: response.data = {'detail': 'La operación no se puede realizar.'}
    return response
