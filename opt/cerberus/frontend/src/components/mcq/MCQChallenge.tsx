'use client';

import { useMutation, useQuery } from '@tanstack/react-query';
import { useEffect, useMemo, useState } from 'react';
import { toast } from 'sonner';
import { api } from '@/lib/api-client';
import { MCQResults } from '@/components/mcq/MCQResults';
import { ProgressBar } from '@/components/mcq/ProgressBar';
import { QuestionCard } from '@/components/mcq/QuestionCard';
import type { MCQConfig, MCQQuestion, MCQSubmitResponse } from '@/types/mcq';

interface MCQChallengeProps {
  challengeId: string;
  config: MCQConfig;
}

export function MCQChallenge({ challengeId, config }: MCQChallengeProps) {
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState<Map<string, string[]>>(new Map());
  const [result, setResult] = useState<MCQSubmitResponse | null>(null);
  const [isDirty, setIsDirty] = useState(false);
  const [timeRemaining, setTimeRemaining] = useState(config.timeLimit ?? 0);

  const questionsQuery = useQuery({
    queryKey: ['mcq-questions', challengeId],
    queryFn: async () => {
      const response = await api.get<{ questions: MCQQuestion[] }>(`/api/v1/challenges/${challengeId}/mcq/questions`, { params: { user_id: 'demo-user' } });
      return response.data.questions;
    }
  });

  useEffect(() => {
    if (!config.timeLimit) return;
    const id = window.setInterval(() => {
      setTimeRemaining((curr) => Math.max(0, curr - 1));
    }, 1000);
    return () => window.clearInterval(id);
  }, [config.timeLimit]);

  useEffect(() => {
    if (config.timeLimit && timeRemaining === 0 && questionsQuery.data && !result) {
      void handleSubmit();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [timeRemaining]);

  useEffect(() => {
    const onBeforeUnload = (event: BeforeUnloadEvent) => {
      if (!isDirty) return;
      event.preventDefault();
      event.returnValue = '';
    };
    window.addEventListener('beforeunload', onBeforeUnload);
    return () => window.removeEventListener('beforeunload', onBeforeUnload);
  }, [isDirty]);

  const submitMutation = useMutation({
    mutationFn: async () => {
      const payload = {
        user_id: 'demo-user',
        answers: (questionsQuery.data ?? []).map((question) => ({
          question_id: question.id,
          selected_option_ids: answers.get(question.id) ?? [],
          time_spent_seconds: config.timeLimit ? (config.timeLimit - timeRemaining) : 0
        }))
      };
      const response = await api.post<MCQSubmitResponse>(`/api/v1/challenges/${challengeId}/mcq/submit`, payload);
      return response.data;
    },
    onSuccess: (data) => {
      setResult(data);
      setIsDirty(false);
      toast.success('Submission received');
    }
  });

  const questions = questionsQuery.data ?? [];
  const current = questions[currentQuestionIndex];

  const handleAnswerChange = (questionId: string, optionIds: string[]) => {
    setAnswers((prev) => new Map(prev).set(questionId, optionIds));
    setIsDirty(true);
  };

  const canSubmit = useMemo(() => questions.length > 0, [questions.length]);

  async function handleSubmit() {
    if (!canSubmit) return;
    if (!window.confirm('Submit final answers?')) return;
    await submitMutation.mutateAsync();
  }

  if (questionsQuery.isLoading) return <div className="brutal-card">Loading questions…</div>;
  if (questionsQuery.isError) return <div className="brutal-card">Unable to load MCQ questions.</div>;
  if (!current) return <div className="brutal-card">No questions available.</div>;

  return (
    <section className="grid gap-4">
      <header className="brutal-card flex flex-col md:flex-row gap-4 md:items-center md:justify-between">
        <ProgressBar current={currentQuestionIndex} total={questions.length} />
        <div className="text-sm" aria-live="polite">Timer: {timeRemaining}s</div>
        <button type="button" className="border p-2" onClick={() => setCurrentQuestionIndex(0)}>Close</button>
      </header>

      <QuestionCard
        question={current}
        selectedOptionIds={answers.get(current.id) ?? []}
        allowMultiple={Boolean(config.allowMultiple || current.type === 'multiple')}
        onChange={(ids) => handleAnswerChange(current.id, ids)}
      />

      <footer className="flex flex-wrap gap-2">
        <button type="button" className="border p-2" disabled={currentQuestionIndex === 0} onClick={() => setCurrentQuestionIndex((index) => Math.max(0, index - 1))}>Previous</button>
        <button type="button" className="border p-2" disabled={currentQuestionIndex >= questions.length - 1} onClick={() => setCurrentQuestionIndex((index) => Math.min(questions.length - 1, index + 1))}>Next</button>
        <button type="button" className="border-2 p-2 bg-accent text-white" onClick={() => void handleSubmit()} disabled={!canSubmit || submitMutation.isPending}>Submit</button>
      </footer>

      {result ? <MCQResults result={result} /> : null}
    </section>
  );
}
