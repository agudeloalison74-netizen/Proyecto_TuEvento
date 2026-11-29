import { useEffect, useState } from "react";

import api from "../services/api";

function AuthenticatedImage({ url, alt, className }) {
    const [src, setSrc] = useState("");
    const [error, setError] = useState(false);

    useEffect(() => {
        let activa = true;
        let urlObjeto = "";
        setError(false);
        setSrc("");

        if (!url) {
            setError(true);
            return undefined;
        }

        if (/^(?:[a-z][a-z\d+.-]*:)?\/\//i.test(url) || /^(data|blob):/i.test(url)) {
            setSrc(url || "");
            return undefined;
        }

        const backendOrigin = new URL(api.defaults.baseURL).origin;
        const imagePath = url.startsWith("/") ? url : `/${url}`;
        const requestUrl = imagePath.startsWith("/muestras/media/")
            ? imagePath
            : new URL(imagePath, backendOrigin).toString();

        api.get(requestUrl, { responseType: "blob" })
            .then((respuesta) => {
                urlObjeto = URL.createObjectURL(respuesta.data);
                if (activa) {
                    setSrc(urlObjeto);
                } else {
                    URL.revokeObjectURL(urlObjeto);
                }
            })
            .catch(() => {
                if (activa) {
                    setError(true);
                }
            });

        return () => {
            activa = false;
            if (urlObjeto) {
                URL.revokeObjectURL(urlObjeto);
            }
        };
    }, [url]);

    if (error) {
        return (
            <div className={`${className} image-load-error`} role="img" aria-label={alt}>
                No se pudo cargar la imagen.
            </div>
        );
    }

    if (!src) {
        return (
            <div className={`${className} image-loading`} role="status">
                Cargando imagen...
            </div>
        );
    }

    return <img className={className} src={src} alt={alt} />;
}

export default AuthenticatedImage;
