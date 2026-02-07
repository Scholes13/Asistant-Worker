'use client'

import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { sessionApi } from '@/lib/api'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { useToast } from '@/hooks/use-toast'
import { Loader2, CheckCircle2, ArrowRight } from 'lucide-react'

interface AddWorkerWizardProps {
  open: boolean
  onOpenChange: (open: boolean) => void
}

type Step = 'credentials' | 'otp' | '2fa' | 'success'

export function AddWorkerWizard({ open, onOpenChange }: AddWorkerWizardProps) {
  const [step, setStep] = useState<Step>('credentials')
  const [formData, setFormData] = useState({
    worker_name: '',
    api_id: '',
    api_hash: '',
    phone_number: '',
    phone_code: '',
    two_factor_password: '',
  })
  const [sessionData, setSessionData] = useState({
    session_id: '',
    phone_code_hash: '',
  })
  const [needsTwoFactor, setNeedsTwoFactor] = useState(false)

  const { toast } = useToast()
  const queryClient = useQueryClient()

  // Step 1: Send OTP
  const startMutation = useMutation({
    mutationFn: () => sessionApi.start({
      worker_name: formData.worker_name,
      api_id: parseInt(formData.api_id),
      api_hash: formData.api_hash,
      phone_number: formData.phone_number,
    }),
    onSuccess: (response) => {
      setSessionData({
        session_id: response.data.session_id,
        phone_code_hash: response.data.phone_code_hash,
      })
      setStep('otp')
      toast({
        title: 'OTP Sent',
        description: response.data.message,
      })
    },
    onError: (error: any) => {
      toast({
        title: 'Error',
        description: error.response?.data?.detail || 'Failed to send OTP',
        variant: 'destructive',
      })
    },
  })

  // Step 2: Verify OTP
  const verifyMutation = useMutation({
    mutationFn: () => sessionApi.verify({
      session_id: sessionData.session_id,
      phone_code_hash: sessionData.phone_code_hash,
      phone_code: formData.phone_code,
      api_id: parseInt(formData.api_id),
      api_hash: formData.api_hash,
      phone_number: formData.phone_number,
      worker_name: formData.worker_name,
      two_factor_password: needsTwoFactor ? formData.two_factor_password : undefined,
    }),
    onSuccess: (response) => {
      setStep('success')
      toast({
        title: 'Success',
        description: response.data.message,
      })
      queryClient.invalidateQueries({ queryKey: ['workers'] })
      queryClient.invalidateQueries({ queryKey: ['telegram-connection'] })
      
      // Auto close after 2 seconds
      setTimeout(() => {
        handleClose()
      }, 2000)
    },
    onError: (error: any) => {
      const errorMsg = error.response?.data?.detail || 'Failed to verify code'
      
      // Check if 2FA is needed
      if (errorMsg.includes('Two-factor authentication')) {
        setNeedsTwoFactor(true)
        setStep('2fa')
      } else {
        toast({
          title: 'Error',
          description: errorMsg,
          variant: 'destructive',
        })
      }
    },
  })

  const handleClose = () => {
    setStep('credentials')
    setFormData({
      worker_name: '',
      api_id: '',
      api_hash: '',
      phone_number: '',
      phone_code: '',
      two_factor_password: '',
    })
    setSessionData({
      session_id: '',
      phone_code_hash: '',
    })
    setNeedsTwoFactor(false)
    onOpenChange(false)
  }

  const handleSubmitCredentials = (e: React.FormEvent) => {
    e.preventDefault()
    startMutation.mutate()
  }

  const handleSubmitOTP = (e: React.FormEvent) => {
    e.preventDefault()
    verifyMutation.mutate()
  }

  const handleSubmit2FA = (e: React.FormEvent) => {
    e.preventDefault()
    verifyMutation.mutate()
  }

  return (
    <Dialog open={open} onOpenChange={handleClose}>
      <DialogContent className="sm:max-w-md bg-card border-border">
        <DialogHeader>
          <DialogTitle className="text-foreground">
            {step === 'credentials' && 'Add New Worker'}
            {step === 'otp' && 'Enter OTP Code'}
            {step === '2fa' && 'Two-Factor Authentication'}
            {step === 'success' && 'Worker Added Successfully!'}
          </DialogTitle>
          <DialogDescription>
            {step === 'credentials' && 'Get your API credentials from my.telegram.org'}
            {step === 'otp' && 'Check your Telegram app for the verification code'}
            {step === '2fa' && 'Enter your two-factor authentication password'}
            {step === 'success' && 'You can now use this worker for mirror jobs'}
          </DialogDescription>
        </DialogHeader>

        {/* Step 1: Credentials Form */}
        {step === 'credentials' && (
          <form onSubmit={handleSubmitCredentials} className="space-y-4 pt-4">
            <div>
              <Label htmlFor="worker_name">Worker Name</Label>
              <Input
                id="worker_name"
                placeholder="My Telegram Account"
                value={formData.worker_name}
                onChange={(e) => setFormData({ ...formData, worker_name: e.target.value })}
                required
                className="bg-background border-border"
              />
            </div>

            <div>
              <Label htmlFor="api_id">API ID</Label>
              <Input
                id="api_id"
                type="number"
                placeholder="12345678"
                value={formData.api_id}
                onChange={(e) => setFormData({ ...formData, api_id: e.target.value })}
                required
                className="bg-background border-border"
              />
              <p className="text-xs text-muted-foreground mt-1">
                Get from <a href="https://my.telegram.org" target="_blank" rel="noopener noreferrer" className="text-primary hover:underline">my.telegram.org</a>
              </p>
            </div>

            <div>
              <Label htmlFor="api_hash">API Hash</Label>
              <Input
                id="api_hash"
                placeholder="abcdef1234567890..."
                value={formData.api_hash}
                onChange={(e) => setFormData({ ...formData, api_hash: e.target.value })}
                required
                className="bg-background border-border"
              />
            </div>

            <div>
              <Label htmlFor="phone_number">Phone Number</Label>
              <Input
                id="phone_number"
                type="tel"
                placeholder="+1234567890"
                value={formData.phone_number}
                onChange={(e) => setFormData({ ...formData, phone_number: e.target.value })}
                required
                className="bg-background border-border"
              />
              <p className="text-xs text-muted-foreground mt-1">
                Include country code (e.g., +62812...)
              </p>
            </div>

            <div className="flex gap-2 pt-4">
              <Button
                type="button"
                variant="outline"
                onClick={handleClose}
                className="flex-1"
              >
                Cancel
              </Button>
              <Button
                type="submit"
                disabled={startMutation.isPending}
                className="flex-1 bg-primary hover:bg-primary/90"
              >
                {startMutation.isPending ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Sending OTP...
                  </>
                ) : (
                  <>
                    Next
                    <ArrowRight className="ml-2 h-4 w-4" />
                  </>
                )}
              </Button>
            </div>
          </form>
        )}

        {/* Step 2: OTP Form */}
        {step === 'otp' && (
          <form onSubmit={handleSubmitOTP} className="space-y-4 pt-4">
            <div>
              <Label htmlFor="phone_code">Verification Code</Label>
              <Input
                id="phone_code"
                placeholder="12345"
                value={formData.phone_code}
                onChange={(e) => setFormData({ ...formData, phone_code: e.target.value })}
                required
                autoFocus
                className="bg-background border-border text-center text-2xl tracking-widest"
                maxLength={5}
              />
              <p className="text-xs text-muted-foreground mt-1 text-center">
                Enter the 5-digit code sent to your Telegram app
              </p>
            </div>

            <div className="flex gap-2 pt-4">
              <Button
                type="button"
                variant="outline"
                onClick={() => setStep('credentials')}
                className="flex-1"
              >
                Back
              </Button>
              <Button
                type="submit"
                disabled={verifyMutation.isPending}
                className="flex-1 bg-primary hover:bg-primary/90"
              >
                {verifyMutation.isPending ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Verifying...
                  </>
                ) : (
                  'Verify & Add Worker'
                )}
              </Button>
            </div>
          </form>
        )}

        {/* Step 3: 2FA Form */}
        {step === '2fa' && (
          <form onSubmit={handleSubmit2FA} className="space-y-4 pt-4">
            <div>
              <Label htmlFor="two_factor_password">2FA Password</Label>
              <Input
                id="two_factor_password"
                type="password"
                placeholder="Enter your cloud password"
                value={formData.two_factor_password}
                onChange={(e) => setFormData({ ...formData, two_factor_password: e.target.value })}
                required
                autoFocus
                className="bg-background border-border"
              />
              <p className="text-xs text-muted-foreground mt-1">
                Your Telegram cloud password (not the OTP code)
              </p>
            </div>

            <div className="flex gap-2 pt-4">
              <Button
                type="button"
                variant="outline"
                onClick={() => setStep('otp')}
                className="flex-1"
              >
                Back
              </Button>
              <Button
                type="submit"
                disabled={verifyMutation.isPending}
                className="flex-1 bg-primary hover:bg-primary/90"
              >
                {verifyMutation.isPending ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Verifying...
                  </>
                ) : (
                  'Verify & Add Worker'
                )}
              </Button>
            </div>
          </form>
        )}

        {/* Step 4: Success */}
        {step === 'success' && (
          <div className="flex flex-col items-center justify-center py-8">
            <div className="w-16 h-16 rounded-full bg-primary/10 flex items-center justify-center mb-4">
              <CheckCircle2 className="h-8 w-8 text-primary" />
            </div>
            <h3 className="text-lg font-semibold text-foreground mb-2">Worker Added!</h3>
            <p className="text-sm text-muted-foreground text-center">
              {formData.worker_name} is now available for mirror jobs
            </p>
          </div>
        )}
      </DialogContent>
    </Dialog>
  )
}
