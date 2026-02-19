import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { apiClient } from '../api/client';
import medicalIllustration from '../assets/medical-illustration.png';

const loginSchema = z.object({
    email: z.string().email('Invalid email address'),
    password: z.string().min(1, 'Password is required'),
});

type LoginFormInputs = z.infer<typeof loginSchema>;

const Login: React.FC = () => {
    const { login } = useAuth();
    const navigate = useNavigate();
    const [error, setError] = useState<string | null>(null);

    const {
        register,
        handleSubmit,
        formState: { errors, isSubmitting },
    } = useForm<LoginFormInputs>({
        resolver: zodResolver(loginSchema),
    });

    const onSubmit = async (data: LoginFormInputs) => {
        try {
            setError(null);
            // Backend OAuth2 expects application/x-www-form-urlencoded (username, password)
            const params = new URLSearchParams();
            params.append('username', data.email);
            params.append('password', data.password);

            const response = await apiClient.post('/auth/login', params, {
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            });

            const { access_token } = response.data;

            // Decode user info from token or fetch /me.
            try {
                const payload = JSON.parse(atob(access_token.split('.')[1]));
                const user = {
                    id: payload.user_id,
                    email: payload.sub,
                    role: payload.role,
                    tenant_id: payload.tenant_id,
                    first_name: '', // Placeholder
                    last_name: '' // Placeholder
                };
                login(access_token, user);
                navigate('/');
            } catch (e) {
                // If decoding fails but we have a token (unlikely but safe fallback)
                console.error("Failed to decode token", e);
                const user = {
                    id: "unknown",
                    email: data.email,
                    role: "viewer",
                    tenant_id: "unknown",
                    first_name: '',
                    last_name: ''
                };
                login(access_token, user);
                navigate('/');
            }

        } catch (err: any) {
            console.error(err);
            setError(err.response?.data?.detail || 'Login failed');
        }
    };

    return (
        <div className="min-h-screen w-full flex items-center justify-center medical-login-container overflow-hidden relative p-4 lg:p-10">

            <div className="w-full max-w-6xl flex flex-col lg:flex-row items-center justify-center gap-10 lg:gap-24 relative z-10">

                {/* Left Side - Branding & Illustration */}
                <div className="w-full lg:w-1/2 flex flex-col justify-center relative text-[var(--medical-dark)]">

                    {/* Decorative Background Element */}
                    <div className="medical-decoration-circle left-[-10%] sm:left-0 opacity-60"></div>


                    {/* Main Content Group */}
                    <div className="flex flex-col items-center lg:items-start mt-10 lg:mt-0">
                        {/* Illustration with improved blending/masking */}
                        <div className="relative w-[300px] lg:w-[400px] flex-shrink-0 mb-6 lg:mb-10">
                            {/* Using mask-image to fade edges if browser supports, else rounded */}
                            <img
                                src={medicalIllustration}
                                alt="Medical Illustration"
                                className="w-full h-auto object-contain drop-shadow-2xl mix-blend-multiply opacity-95"
                            />
                        </div>

                        <div className="max-w-lg text-center lg:text-left">
                            <div className="inline-flex items-center gap-2 mb-4 px-3 py-1 border border-black/80 rounded-full text-xs font-bold tracking-wide uppercase bg-black/5">
                                <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse"></span>
                                Secure Access
                            </div>
                            <h1 className="text-5xl lg:text-7xl font-black mb-6 leading-[0.95] text-gray-900 tracking-tighter">
                                Advanced <br />
                                Data Protection
                            </h1>
                            <p className="text-lg text-gray-800 font-medium mb-8 leading-relaxed opacity-90">
                                Enterprise-grade security for modern healthcare systems.
                            </p>

                            <div className="flex gap-4 justify-center lg:justify-start">
                                <button className="px-8 py-3 bg-black text-white rounded-xl font-bold hover:bg-gray-800 transition-all shadow-lg hover:shadow-xl transform hover:-translate-y-1 text-sm">
                                    Get Started
                                </button>
                                <button className="px-8 py-3 border-2 border-black rounded-xl font-bold hover:bg-black/5 transition-colors text-sm">
                                    Learn More
                                </button>
                            </div>
                        </div>
                    </div>

                    {/* Footer Text */}
                    <div className="absolute bottom-0 text-xs font-bold text-gray-900/50 uppercase tracking-widest hidden lg:block lg:-bottom-20">
                        10 Years of Excellence
                    </div>
                </div>

                {/* Right Side - Login Form - Moved Closer */}
                <div className="w-full lg:w-[450px] flex-shrink-0 relative z-20">
                    <div className="medical-card w-full p-8 sm:p-10 text-white shadow-2xl relative overflow-hidden backdrop-blur-xl bg-black/80">
                        <div className="mb-8">
                            <h2 className="text-3xl font-bold mb-2">Login Now</h2>
                            <p className="text-gray-400 text-sm">Welcome back, please sign in to continue.</p>
                        </div>

                        <form className="space-y-6" onSubmit={handleSubmit(onSubmit)}>
                            <div>
                                <label className="block text-sm font-medium text-gray-300 mb-2">Email Address</label>
                                <input
                                    {...register('email')}
                                    type="email"
                                    className="medical-input w-full text-black"
                                    placeholder="doctor@hospital.com"
                                />
                                {errors.email && <p className="text-red-400 text-xs mt-1">{errors.email.message}</p>}
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-300 mb-2">Password</label>
                                <input
                                    {...register('password')}
                                    type="password"
                                    className="medical-input w-full text-black"
                                    placeholder="••••••••"
                                />
                                {errors.password && <p className="text-red-400 text-xs mt-1">{errors.password.message}</p>}
                            </div>

                            {error && <div className="text-red-400 text-sm text-center bg-red-900/20 p-2 rounded">{error}</div>}

                            <div className="flex items-center justify-between text-sm">
                                <label className="flex items-center text-gray-400 hover:text-white cursor-pointer">
                                    <input type="checkbox" className="mr-2 rounded bg-gray-700 border-none text-[var(--medical-green)] focus:ring-0" />
                                    Remember
                                </label>
                                <a href="#" className="text-[var(--medical-peach)] hover:text-white transition-colors">Forgot Passcode?</a>
                            </div>

                            <button
                                type="submit"
                                disabled={isSubmitting}
                                className="medical-button w-full flex items-center justify-center gap-2"
                            >
                                {isSubmitting ? 'Signing in...' : 'Login Now'}
                                {!isSubmitting && <span>&rarr;</span>}
                            </button>

                            <p className="text-xs text-center text-gray-500 mt-6">
                                By login, you agree to our <a href="#" className="underline hover:text-gray-300">Terms & Conditions</a>
                            </p>
                        </form>
                    </div>
                </div>

                {/* Mobile Footer Links */}
                <div className="absolute bottom-4 right-4 flex gap-4 text-xs font-medium text-[var(--medical-dark)] lg:hidden">
                </div>
            </div>
        </div>
    );
};

export default Login;
