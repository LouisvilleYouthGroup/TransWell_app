# exception_handler.py

import traceback
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

def api_exception_handler(exc, context):
    # 1. Call DRF's default exception handler first
    response = exception_handler(exc, context)

    # 2. If it's a known DRF exception (e.g., validation error), return the standard response
    if response is not None:
        return response

    # 3. If standard handler returned None, it's an unhandled server error (500)
    
    request = context.get('request')
    # Check if the path is an API endpoint (optional)
    if request and request.path.startswith('/api/'): # Adjust '/api/' as needed
        
        # Capture the full traceback as a string
        # traceback.format_exc() captures the current exception and its traceback
        stack_trace = traceback.format_exc()
        
        # Log the exception (highly recommended)
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Unhandled server error: {exc}", exc_info=True)

        # Create the JSON response including the stack trace
        data = {
            'status': 'error',
            'message': 'A server error occurred. See detail for stack trace.',
            'detail': {
                'exception_type': type(exc).__name__,
                'exception_message': str(exc),
                # IMPORTANT: Include the stack trace here for debugging
                'stack_trace': stack_trace 
            }
        }
        
        return Response(data, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    # 4. Fallback for non-API requests
    return None