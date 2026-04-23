import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  BarChart3, 
  Clock, 
  RotateCcw, 
  Lightbulb, 
  ChevronLeft, 
  Home, 
  TrendingUp,
  BrainCircuit,
  Zap,
  Loader2,
  AlertCircle
} from 'lucide-react';
import { learnerApi } from '../api';

export default function Analytics() {
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        const res = await learnerApi.getAnalytics();
        console.log("DEBUG [Frontend]: Received Analytics Data:", res);
        setData(res);
      } catch (err) {
        setError("Failed to load analytics data.");
      } finally {
        setLoading(false);
      }
    };
    fetchAnalytics();
  }, []);

  if (loading) return (
    <div className="flex h-screen items-center justify-center bg-slate-50 flex-col gap-4">
      <Loader2 size={48} className="animate-spin text-indigo-600" />
      <p className="font-black text-xs uppercase tracking-widest text-slate-400">Loading Behavioral Analytics...</p>
    </div>
  );

  if (error || !data) return (
    <div className="flex h-screen items-center justify-center bg-slate-50 flex-col gap-4">
      <AlertCircle size={48} className="text-red-500" />
      <p className="font-bold text-slate-800">{error || "No analytics data available"}</p>
      <button onClick={() => navigate('/dashboard')} className="text-indigo-600 font-bold hover:underline flex items-center gap-2">
        <Home size={16} /> Back to Dashboard
      </button>
    </div>
  );

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col font-sans">
      <header className="h-20 bg-white border-b border-slate-100 px-8 flex items-center justify-between sticky top-0 z-40">
        <div className="flex items-center gap-6">
          <button 
            onClick={() => navigate('/dashboard')}
            className="flex items-center gap-2 px-4 py-2 hover:bg-slate-50 rounded-xl text-slate-500 font-bold text-xs transition-all border border-slate-100"
          >
            <ChevronLeft size={16} /> Back
          </button>
          <div className="h-6 w-px bg-slate-200" />
          <h1 className="font-black text-slate-900 tracking-tight flex items-center gap-2">
            <BarChart3 size={20} className="text-indigo-600" /> Clickstream Analytics
          </h1>
        </div>
        <div className="flex items-center gap-3">
          <span className="text-[10px] font-black uppercase tracking-widest text-slate-400">Current Behavior</span>
          <div className={`px-4 py-1.5 rounded-full text-xs font-black uppercase tracking-widest shadow-sm ${
            data?.overall_behavior === 'advanced' ? 'bg-green-500 text-white' :
            data?.overall_behavior === 'confused' ? 'bg-amber-500 text-white' :
            data?.overall_behavior === 'disengaged' ? 'bg-red-500 text-white' : 'bg-indigo-600 text-white'
          }`}>
            {data?.overall_behavior || 'Regular'}
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-8 py-12 w-full">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-12">
           <div className="bg-white p-8 rounded-[2rem] border border-slate-100 shadow-sm">
             <div className="w-12 h-12 bg-indigo-50 rounded-2xl flex items-center justify-center text-indigo-600 mb-6">
               <TrendingUp size={24} />
             </div>
             <h3 className="text-[10px] font-black uppercase tracking-widest text-slate-400 mb-1">Topics Studied</h3>
             <p className="text-4xl font-black text-slate-900">{data?.topic_analytics?.length || 0}</p>
           </div>
           
           <div className="bg-white p-8 rounded-[2rem] border border-slate-100 shadow-sm">
             <div className="w-12 h-12 bg-emerald-50 rounded-2xl flex items-center justify-center text-emerald-600 mb-6">
               <Clock size={24} />
             </div>
             <h3 className="text-[10px] font-black uppercase tracking-widest text-slate-400 mb-1">Total Time</h3>
             <p className="text-4xl font-black text-slate-900">
               {Math.round((data?.topic_analytics || []).reduce((acc, t) => acc + (t.total_time || 0), 0) / 60)} <span className="text-lg text-slate-400">min</span>
             </p>
           </div>

           <div className="bg-white p-8 rounded-[2rem] border border-slate-100 shadow-sm">
             <div className="w-12 h-12 bg-purple-50 rounded-2xl flex items-center justify-center text-purple-600 mb-6">
               <BrainCircuit size={24} />
             </div>
             <h3 className="text-[10px] font-black uppercase tracking-widest text-slate-400 mb-1">Total Attempts</h3>
             <p className="text-4xl font-black text-slate-900">
               {(data?.topic_analytics || []).reduce((acc, t) => acc + (t.total_attempts || 0), 0)}
             </p>
           </div>
        </div>

        <h2 className="text-xl font-black text-slate-900 mb-8 flex items-center gap-2 px-2">
          <Zap size={20} className="text-amber-500" /> Topic Performance Breakdown
        </h2>

        <div className="space-y-4">
          {(data?.topic_analytics || []).map((topic, idx) => (
            <div key={idx} className="bg-white p-8 rounded-[2.5rem] border border-slate-100 shadow-sm hover:shadow-md transition-shadow flex flex-col md:flex-row items-center justify-between gap-8">
              <div className="flex items-center gap-6 flex-1">
                <div className={`w-14 h-14 rounded-2xl flex items-center justify-center font-black text-xl ${
                  topic.behavior === 'advanced' ? 'bg-green-50 text-green-600' :
                  topic.behavior === 'confused' ? 'bg-amber-50 text-amber-600' :
                  topic.behavior === 'disengaged' ? 'bg-red-50 text-red-600' : 'bg-slate-50 text-slate-600'
                }`}>
                  {idx + 1}
                </div>
                <div>
                  <h3 className="text-xl font-bold text-slate-900 mb-1">{topic.topic}</h3>
                  <div className="flex gap-4 items-center">
                    <span className="flex items-center gap-1.5 text-xs font-bold text-slate-400 uppercase tracking-widest">
                      <Clock size={14} /> {Math.round((topic.total_time || 0) / 60)}m {(topic.total_time || 0) % 60}s
                    </span>
                    <div className="w-1.5 h-1.5 rounded-full bg-slate-200" />
                    <span className="flex items-center gap-1.5 text-xs font-bold text-slate-400 uppercase tracking-widest">
                      <RotateCcw size={14} /> {topic.total_attempts || 0} Attempts
                    </span>
                    <div className="w-1.5 h-1.5 rounded-full bg-slate-200" />
                    <span className="flex items-center gap-1.5 text-xs font-bold text-slate-400 uppercase tracking-widest">
                      <Lightbulb size={14} /> {topic.total_hints || 0} Hints
                    </span>
                  </div>
                </div>
              </div>

              <div className="flex flex-col items-end gap-2">
                <span className="text-[10px] font-black uppercase tracking-widest text-slate-400">Topic Behavior</span>
                <div className={`px-6 py-2 rounded-2xl text-xs font-black uppercase tracking-widest shadow-sm ${
                  topic.behavior === 'advanced' ? 'bg-green-50 text-green-600' :
                  topic.behavior === 'confused' ? 'bg-amber-50 text-amber-600' :
                  topic.behavior === 'disengaged' ? 'bg-red-50 text-red-600' : 'bg-slate-50 text-slate-600'
                }`}>
                  {topic.behavior}
                </div>
              </div>
            </div>
          ))}

          {(!data?.topic_analytics || data.topic_analytics.length === 0) && (
            <div className="bg-white p-20 rounded-[3rem] border border-slate-100 text-center flex flex-col items-center">
              <BarChart3 size={64} className="text-slate-100 mb-6" />
              <h3 className="text-2xl font-black text-slate-900 mb-2">No analytics data available</h3>
              <p className="text-slate-500 font-medium max-w-sm">
                Complete your first module assessment to unlock personalized behavioral insights.
              </p>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
