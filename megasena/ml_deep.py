"""Optional CPU/CUDA sequence models with deterministic training requested."""
import os

def fit(name,x,y,seed,epochs,device="cpu"):
    if device not in ("cpu","cuda"): raise ValueError("Dispositivo inválido")
    if device=="cuda": os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG",":4096:8")
    try:
        import torch
        from torch import nn
    except ImportError as exc:
        raise RuntimeError("Instale requirements-deep.txt (PyTorch CPU)") from exc
    if device=="cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA solicitado, mas GPU indisponível")
    torch.manual_seed(seed)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    class SequenceModel(nn.Module):
        def __init__(self):
            super().__init__()
            self.name=name
            if name=="lstm": self.encoder=nn.LSTM(60,32,batch_first=True)
            elif name=="gru": self.encoder=nn.GRU(60,32,batch_first=True)
            elif name=="transformer":
                self.project=nn.Linear(60,32)
                self.position=nn.Parameter(torch.zeros(1,len(x[0]),32))
                self.encoder=nn.TransformerEncoder(nn.TransformerEncoderLayer(32,4,64,dropout=0,batch_first=True),1)
            else: raise ValueError("Modelo inválido")
            self.head=nn.Linear(32,60)
        def forward(self,v):
            if self.name=="transformer":
                h=self.encoder(self.project(v)+self.position)
            else: h,_=self.encoder(v)
            return self.head(h[:,-1,:])
    model=SequenceModel().to(device)
    data=torch.tensor(x,dtype=torch.float32,device=device)
    target=torch.tensor(y,dtype=torch.float32,device=device)
    optimizer=torch.optim.Adam(model.parameters(),lr=.002)
    loss_fn=nn.BCEWithLogitsLoss()
    gen=torch.Generator().manual_seed(seed)
    model.train()
    for _ in range(epochs):
        for ids in torch.randperm(len(data),generator=gen).split(32):
            ids=ids.to(device)
            optimizer.zero_grad()
            loss=loss_fn(model(data[ids]),target[ids])
            loss.backward(); optimizer.step()
    model.eval()
    return model

def predict(model,x):
    import torch
    with torch.no_grad():
        device=next(model.parameters()).device
        return torch.sigmoid(model(torch.tensor([x],dtype=torch.float32,device=device)))[0].cpu().tolist()
