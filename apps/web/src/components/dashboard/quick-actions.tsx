'use client'

import Link from 'next/link'
import { Copy, Download, RefreshCcw, ArrowRight, Sparkles } from 'lucide-react'

const actions = [
	{
		title: 'Mirror Channel',
		description: 'Copy videos from one channel to another',
		href: '/dashboard/mirror',
		icon: Copy,
		color: 'text-primary',
		bg: 'bg-primary/10',
		stats: '7,383 videos available',
	},
	{
		title: 'Download Video',
		description: 'Download from YouTube, TikTok, Instagram',
		href: '/dashboard/download',
		icon: Download,
		color: 'text-primary',
		bg: 'bg-primary/10',
		stats: 'Supports 1000+ sites',
	},
	{
		title: 'Auto-Sync',
		description: 'Set up automatic channel sync rules',
		href: '/dashboard/sync',
		icon: RefreshCcw,
		color: 'text-primary',
		bg: 'bg-primary/10',
		stats: 'Real-time monitoring',
	},
]

export function QuickActions() {
	return (
		<div className="rounded-xl bg-card border border-border p-6 shadow-sm">
			<div className="flex items-center justify-between mb-6">
				<div>
					<h3 className="text-lg font-semibold text-foreground flex items-center gap-2">
						<Sparkles className="h-5 w-5 text-primary" />
						Quick Actions
					</h3>
					<p className="text-sm text-muted-foreground">Start a new task</p>
				</div>
			</div>

			<div className="grid gap-4 md:grid-cols-3">
				{actions.map((action) => (
					<Link
						key={action.title}
						href={action.href}
						className="group relative overflow-hidden rounded-xl border border-border bg-secondary/30 p-4 hover:border-primary/50 transition-all duration-300"
					>
						<div className="flex items-start justify-between mb-4">
							<div
								className={`p-2.5 rounded-lg ${action.bg} border border-primary/10 transition-colors group-hover:bg-primary/20`}
							>
								<action.icon className={`h-5 w-5 ${action.color}`} />
							</div>
							<ArrowRight className="h-5 w-5 text-muted-foreground group-hover:text-primary transform group-hover:translate-x-1 transition-all" />
						</div>

						<div className="space-y-1">
							<h4 className="font-semibold text-foreground group-hover:text-primary transition-colors">
								{action.title}
							</h4>
							<p className="text-xs text-muted-foreground line-clamp-2">
								{action.description}
							</p>
						</div>

						<div className="mt-4 pt-4 border-t border-border flex items-center gap-2">
							<div className="w-1.5 h-1.5 rounded-full bg-primary animate-pulse"></div>
							<span className="text-xs font-medium text-muted-foreground">
								{action.stats}
							</span>
						</div>
					</Link>
				))}
			</div>
		</div>
	)
}
