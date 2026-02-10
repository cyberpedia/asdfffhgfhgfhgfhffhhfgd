'use client';

import { zodResolver } from '@hookform/resolvers/zod';
import { useForm } from 'react-hook-form';
import { z } from 'zod';

const loginSchema = z.object({
  username: z.string().min(3),
  password: z.string().min(8)
});

type LoginForm = z.infer<typeof loginSchema>;

export default function LoginPage() {
  const { register, handleSubmit, formState: { errors } } = useForm<LoginForm>({ resolver: zodResolver(loginSchema) });

  const onSubmit = (values: LoginForm) => {
    localStorage.setItem('cerberus_last_user', values.username);
  };

  return (
    <main className="min-h-screen grid place-items-center p-4">
      <form onSubmit={handleSubmit(onSubmit)} className="w-full max-w-md brutal-card grid gap-3" aria-live="polite">
        <h1 className="text-3xl font-bold">ACCESS_NODE</h1>
        <label className="grid gap-1">
          Username
          <input className="border p-2" {...register('username')} />
          {errors.username && <span className="text-accent">{errors.username.message}</span>}
        </label>
        <label className="grid gap-1">
          Password
          <input type="password" className="border p-2" {...register('password')} />
          {errors.password && <span className="text-accent">{errors.password.message}</span>}
        </label>
        <button className="border-2 border-black dark:border-white p-2 bg-accent text-white" type="submit">Authenticate</button>
      </form>
    </main>
  );
}
