import { LoginForm } from '@/components/auth/login-form'
import { Activity, ShieldCheck, Zap } from 'lucide-react'

export default function LoginPage() {
  return (
    <div className="min-h-screen flex text-foreground bg-background">
      {/* Left Side - Branding & Features */}
      <div className="hidden lg:flex lg:w-1/2 relative bg-black border-r border-border overflow-hidden">
        {/* Abstract Background Elements - Subtle & Professional */}
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top_left,_var(--tw-gradient-stops))] from-green-900/20 via-black to-black"></div>
        
        {/* Grid Pattern Overlay */}
        <div className="absolute inset-0 bg-[linear-gradient(rgba(255,255,255,0.03)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.03)_1px,transparent_1px)] bg-[size:50px_50px] opacity-50" />
        
        {/* Content */}
        <div className="relative z-10 flex flex-col justify-between p-16 h-full">
          {/* Logo */}
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-primary/20 backdrop-blur-sm rounded-lg flex items-center justify-center border border-primary/20">
              <Zap className="w-6 h-6 text-primary" />
            </div>
            <span className="text-2xl font-bold tracking-tight text-white">Moviestream</span>
          </div>
          
          {/* Main Content */}
          <div className="space-y-8">
            <div className="space-y-4">
              <h1 className="text-4xl font-bold leading-tight tracking-tight text-white">
                Enterprise Grade
                <br />
                <span className="text-primary">
                  Media Mirroring
                </span>
              </h1>
              <p className="text-lg text-muted-foreground max-w-md">
                Secure, high-performance automated video distribution platform for professional channels.
              </p>
            </div>
            
            {/* Features - Minimalist */}
            <div className="space-y-6 pt-8 border-t border-border/50">
              <div className="flex items-center gap-4">
                <div className="p-2 rounded-lg bg-green-500/10 border border-green-500/20">
                  <Zap className="w-5 h-5 text-green-500" />
                </div>
                <div>
                  <h3 className="font-semibold text-white">High Velocity</h3>
                  <p className="text-sm text-muted-foreground">Real-time channel synchronization</p>
                </div>
              </div>
              
              <div className="flex items-center gap-4">
                <div className="p-2 rounded-lg bg-green-500/10 border border-green-500/20">
                  <ShieldCheck className="w-5 h-5 text-green-500" />
                </div>
                <div>
                  <h3 className="font-semibold text-white">Secure Pipeline</h3>
                  <p className="text-sm text-muted-foreground">Encrypted transfer protocols</p>
                </div>
              </div>

              <div className="flex items-center gap-4">
                 <div className="p-2 rounded-lg bg-green-500/10 border border-green-500/20">
                  <Activity className="w-5 h-5 text-green-500" />
                </div>
                <div>
                  <h3 className="font-semibold text-white">Analytics Ready</h3>
                  <p className="text-sm text-muted-foreground">Comprehensive performance tracking</p>
                </div>
              </div>
            </div>
          </div>
          
          {/* Footer */}
          <div className="flex items-center gap-4 text-sm text-muted-foreground">
            <span>© 2024 Moviestream Inc.</span>
            <span className="w-1 h-1 rounded-full bg-border" />
            <span>v2.1.0 Enterprise</span>
          </div>
        </div>
      </div>
      
      {/* Right Side - Login Form */}
      <div className="w-full lg:w-1/2 flex items-center justify-center p-8 bg-black">
        <div className="w-full max-w-md space-y-8">
          <div className="text-center space-y-2 lg:hidden">
             <div className="flex items-center justify-center gap-2 mb-6">
                <div className="w-10 h-10 bg-primary/20 backdrop-blur-sm rounded-lg flex items-center justify-center border border-primary/20">
                  <Zap className="w-6 h-6 text-primary" />
                </div>
                <span className="text-2xl font-bold tracking-tight text-white">Moviestream</span>
            </div>
            <h1 className="text-2xl font-bold text-white">Welcome Back</h1>
            <p className="text-muted-foreground">Access your enterprise dashboard</p>
          </div>
          
          <LoginForm />
        </div>
      </div>
    </div>
  )
}
