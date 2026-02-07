'use client'

import { useState, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { filesystemApi } from '@/lib/api'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { ScrollArea } from '@/components/ui/scroll-area'
import {
  Folder,
  FolderOpen,
  ChevronRight,
  HardDrive,
  ArrowUp,
  Loader2,
  FolderPlus,
  Check,
} from 'lucide-react'

interface FolderItem {
  name: string
  path: string
  is_dir: boolean
  has_children: boolean
}

interface FolderPickerProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  onSelect: (path: string) => void
  initialPath?: string
}

export function FolderPicker({ open, onOpenChange, onSelect, initialPath }: FolderPickerProps) {
  const [currentPath, setCurrentPath] = useState(initialPath || '/')
  const [selectedPath, setSelectedPath] = useState('')
  const [newFolderName, setNewFolderName] = useState('')
  const [showNewFolder, setShowNewFolder] = useState(false)

  // Fetch folder contents
  const { data, isLoading, refetch } = useQuery({
    queryKey: ['filesystem-browse', currentPath],
    queryFn: async () => {
      const response = await filesystemApi.browse(currentPath)
      return response.data as {
        current_path: string
        parent_path: string | null
        folders: FolderItem[]
        drives: string[] | null
      }
    },
    enabled: open,
  })

  // Reset when dialog opens
  useEffect(() => {
    if (open) {
      setCurrentPath(initialPath || '/')
      setSelectedPath('')
    }
  }, [open, initialPath])

  const handleFolderClick = (folder: FolderItem) => {
    if (folder.has_children || folder.path.endsWith('/')) {
      setCurrentPath(folder.path)
      setSelectedPath(folder.path)
    } else {
      setSelectedPath(folder.path)
    }
  }

  const handleFolderDoubleClick = (folder: FolderItem) => {
    setCurrentPath(folder.path)
    setSelectedPath(folder.path)
  }

  const handleGoUp = () => {
    if (data?.parent_path) {
      setCurrentPath(data.parent_path)
    }
  }

  const handleSelect = () => {
    const pathToSelect = selectedPath || currentPath
    if (pathToSelect && pathToSelect !== '/') {
      onSelect(pathToSelect)
      onOpenChange(false)
    }
  }

  const handleCreateFolder = async () => {
    if (!newFolderName.trim()) return
    
    try {
      const newPath = `${currentPath}/${newFolderName}`.replace('//', '/')
      await filesystemApi.createFolder(newPath)
      setNewFolderName('')
      setShowNewFolder(false)
      refetch()
    } catch (err) {
      console.error('Failed to create folder:', err)
    }
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[600px]">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <FolderOpen className="h-5 w-5 text-primary" />
            Select Folder
          </DialogTitle>
          <DialogDescription>
            Browse and select a folder for local storage
          </DialogDescription>
        </DialogHeader>

        {/* Current Path */}
        <div className="flex items-center gap-2 px-3 py-2 bg-muted rounded-md">
          <HardDrive className="h-4 w-4 text-muted-foreground" />
          <code className="text-sm flex-1 truncate">{data?.current_path || currentPath}</code>
        </div>

        {/* Toolbar */}
        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={handleGoUp}
            disabled={!data?.parent_path}
          >
            <ArrowUp className="h-4 w-4 mr-1" />
            Up
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={() => setShowNewFolder(!showNewFolder)}
          >
            <FolderPlus className="h-4 w-4 mr-1" />
            New Folder
          </Button>
        </div>

        {/* New Folder Input */}
        {showNewFolder && (
          <div className="flex items-center gap-2">
            <Input
              placeholder="Folder name"
              value={newFolderName}
              onChange={(e) => setNewFolderName(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleCreateFolder()}
              className="flex-1"
            />
            <Button size="sm" onClick={handleCreateFolder}>
              Create
            </Button>
          </div>
        )}

        {/* Folder List */}
        <ScrollArea className="h-[300px] border rounded-md">
          {isLoading ? (
            <div className="flex items-center justify-center h-full">
              <Loader2 className="h-6 w-6 animate-spin text-muted-foreground" />
            </div>
          ) : (
            <div className="p-2">
              {/* Drives (Windows) */}
              {currentPath === '/' && data?.drives && (
                <div className="space-y-1">
                  {data.drives.map((drive) => (
                    <div
                      key={drive}
                      className={`flex items-center gap-2 px-3 py-2 rounded-md cursor-pointer hover:bg-accent ${
                        selectedPath === drive ? 'bg-primary/10 border border-primary' : ''
                      }`}
                      onClick={() => handleFolderClick({ name: drive, path: drive, is_dir: true, has_children: true })}
                      onDoubleClick={() => handleFolderDoubleClick({ name: drive, path: drive, is_dir: true, has_children: true })}
                    >
                      <HardDrive className="h-5 w-5 text-primary" />
                      <span className="font-medium">{drive}</span>
                      <ChevronRight className="h-4 w-4 ml-auto text-muted-foreground" />
                    </div>
                  ))}
                </div>
              )}

              {/* Folders */}
              {data?.folders && data.folders.length > 0 ? (
                <div className="space-y-1">
                  {data.folders.map((folder) => (
                    <div
                      key={folder.path}
                      className={`flex items-center gap-2 px-3 py-2 rounded-md cursor-pointer hover:bg-accent ${
                        selectedPath === folder.path ? 'bg-primary/10 border border-primary' : ''
                      }`}
                      onClick={() => handleFolderClick(folder)}
                      onDoubleClick={() => handleFolderDoubleClick(folder)}
                    >
                      {selectedPath === folder.path ? (
                        <FolderOpen className="h-5 w-5 text-primary" />
                      ) : (
                        <Folder className="h-5 w-5 text-muted-foreground" />
                      )}
                      <span className="flex-1 truncate">{folder.name}</span>
                      {folder.has_children && (
                        <ChevronRight className="h-4 w-4 text-muted-foreground" />
                      )}
                    </div>
                  ))}
                </div>
              ) : currentPath !== '/' ? (
                <div className="text-center py-8 text-muted-foreground">
                  <Folder className="h-12 w-12 mx-auto mb-2 opacity-50" />
                  <p>No subfolders</p>
                  <p className="text-xs">You can select this folder or create a new one</p>
                </div>
              ) : null}
            </div>
          )}
        </ScrollArea>

        {/* Selected Path */}
        {selectedPath && (
          <div className="flex items-center gap-2 text-sm">
            <Check className="h-4 w-4 text-primary" />
            <span className="text-muted-foreground">Selected:</span>
            <code className="text-primary">{selectedPath}</code>
          </div>
        )}

        <DialogFooter>
          <Button variant="outline" onClick={() => onOpenChange(false)}>
            Cancel
          </Button>
          <Button 
            onClick={handleSelect}
            disabled={!selectedPath && currentPath === '/'}
          >
            <Check className="h-4 w-4 mr-2" />
            Select Folder
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
