import secrets
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.config import API_SECRET_KEY

# ==============================================================================
# Seguridad y Autenticación por Pre-Shared Key (app/core/security.py)
# ==============================================================================
# Valida la cabecera de autorización Bearer contra el API_SECRET_KEY configurado.
# Protege toda la API de acceso no autorizado.
# ==============================================================================

security_scheme = HTTPBearer(auto_error=True)


def verify_api_key(credentials: HTTPAuthorizationCredentials = Depends(security_scheme)) -> str:
    """
    Verifica que el token Bearer proporcionado en la cabecera de la solicitud
    coincida exactamente con la clave secreta del servidor (API_SECRET_KEY).
    Utiliza secrets.compare_digest para prevenir ataques de temporización.

    Args:
        credentials (HTTPAuthorizationCredentials): Credenciales extraídas por FastAPI del header Authorization.

    Returns:
        str: El token validado si es correcto.

    Raises:
        HTTPException (401 Unauthorized): Si el token es inválido, no coincide o no se proporciona.
    """
    token = credentials.credentials
    if not secrets.compare_digest(token, API_SECRET_KEY):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales de autenticación inválidas o ausentes.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token
