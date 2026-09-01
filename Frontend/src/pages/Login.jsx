import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { iniciarSesion } from "../services/authService";
import { useAuth } from "../context/AuthContext";

function Login() {

  const navigate = useNavigate();

  const { login } = useAuth();

  const [formulario, setFormulario] = useState({
    correo_usuario: "",
    contrasena_usuario: "",
  });

  const [error, setError] = useState("");

  const handleChange = (e) => {

    setFormulario({
      ...formulario,
      [e.target.name]: e.target.value,
    });

  };

  const handleSubmit = async (e) => {

    e.preventDefault();

    setError("");

    try {

      const respuesta = await iniciarSesion(formulario);

      login(respuesta.access_token);

      navigate("/reserva");

    } catch (error) {

      console.error(error);

      setError(
        "No fue posible iniciar sesión. Verifica tus datos."
      );

    }

  };

  return (

    <div className="container py-5">

      <div className="row justify-content-center">

        <div className="col-md-6 col-lg-5">

          <div className="card shadow">

            <div className="card-body p-4">

              <h2 className="text-center mb-4">
                Iniciar sesión
              </h2>

              {error && (
                <div className="alert alert-danger">
                  {error}
                </div>
              )}

              <form onSubmit={handleSubmit}>

                <div className="mb-3">

                  <label className="form-label">
                    Correo electrónico
                  </label>

                  <input
                    type="email"
                    name="correo_usuario"
                    className="form-control"
                    value={formulario.correo_usuario}
                    onChange={handleChange}
                    required
                  />

                </div>

                <div className="mb-3">

                  <label className="form-label">
                    Contraseña
                  </label>

                  <input
                    type="password"
                    name="contrasena_usuario"
                    className="form-control"
                    value={formulario.contrasena_usuario}
                    onChange={handleChange}
                    required
                  />

                </div>

                <button
                  type="submit"
                  className="btn w-100"
                  style={{
                    backgroundColor: "#6C2BD9",
                    color: "#FFFFFF",
                  }}
                >
                  Iniciar sesión
                </button>

              </form>

              <p className="text-center mt-3">

                ¿No tienes una cuenta?{" "}

                <Link to="/registro">
                  Regístrate
                </Link>

              </p>

            </div>

          </div>

        </div>

      </div>

    </div>

  );
}

export default Login;