"use client"
import React, { useCallback, useEffect, useState } from 'react';
import {
  ReactFlow,
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
  BackgroundVariant,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useParams } from 'next/navigation';

export default function InvestigationGraph() {
  const params = useParams();
  const id = params.id as string;
  
  const [nodes, setNodes, onNodesChange] = useNodesState<any>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<any>([]);
  const [campaignName, setCampaignName] = useState("Loading...");

  useEffect(() => {
    async function fetchGraph() {
      try {
        const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/campaigns/${id}/graph`);
        const data = await res.json();
        
        if (data.nodes && data.nodes.length > 0) {
          setNodes(data.nodes);
          setEdges(data.edges);
          setCampaignName(data.campaign_name || "Unknown Campaign");
        }
      } catch (e) {
        console.error("Failed to load graph", e);
      }
    }
    
    if (id) {
      fetchGraph();
    }
  }, [id, setNodes, setEdges]);

  const onConnect = useCallback(
    (params: any) => setEdges((eds) => addEdge(params, eds)),
    [setEdges],
  );

  return (
    <div className="space-y-4 h-[calc(100vh-8rem)] flex flex-col">
      <div className="flex justify-between items-center shrink-0">
        <div>
          <h1 className="text-2xl font-bold">Investigation: {campaignName}</h1>
          <p className="text-sm text-muted-foreground">Entity relationship graph showing correlated incidents.</p>
        </div>
        <Badge variant="destructive">Active Campaign Detected</Badge>
      </div>
      
      <Card className="flex-1 overflow-hidden">
        <CardContent className="p-0 h-full w-full relative">
          {nodes.length > 0 ? (
            <ReactFlow
              nodes={nodes}
              edges={edges}
              onNodesChange={onNodesChange}
              onEdgesChange={onEdgesChange}
              onConnect={onConnect}
              colorMode="dark"
              fitView
            >
              <Controls />
              <MiniMap style={{ backgroundColor: '#1e293b' }} />
              <Background variant={BackgroundVariant.Dots} gap={12} size={1} />
            </ReactFlow>
          ) : (
            <div className="flex h-full items-center justify-center text-muted-foreground">
              Loading network data...
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
