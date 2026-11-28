import * as React from "react"
import ForceGraph2D, {
  ForceGraphMethods,
  ForceGraphProps,
  GraphData,
  NodeObject,
} from "react-force-graph-2d"

type GraphNode = {
  color?: string
}

type GraphLink = Record<string, unknown>

export interface GraphViewerProps extends ForceGraphProps<GraphNode, GraphLink> {
  data: GraphData<GraphNode, GraphLink>
  width?: number
  height?: number
}

export function GraphViewer({ data, width = 800, height = 600, ...props }: GraphViewerProps) {
  const fgRef = React.useRef<ForceGraphMethods<GraphNode, GraphLink> | undefined>(undefined)

  React.useEffect(() => {
    if (fgRef.current) {
      fgRef.current.d3Force('charge')?.strength(-120)
    }
  }, [])

  return (
    <div className="border rounded-md overflow-hidden bg-background">
      <ForceGraph2D
        ref={fgRef}
        graphData={data}
        width={width}
        height={height}
        nodeLabel="id"
        nodeColor={(node: NodeObject<GraphNode>) => node.color || "hsl(var(--primary))"}
        linkColor={() => "hsl(var(--border))"}
        backgroundColor="hsl(var(--background))"
        {...props}
      />
    </div>
  )
}
