"""Optional CPU sequence models with reproducible training."""
def fit(name,x,y,seed,epochs):
    try:
        import torch
        from torch import nn
    except ImportError as exc:
        raise RuntimeError("Instale requirements-deep.txt (PyTorch CPU)") from exc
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
    model=SequenceModel()
    data=torch.tensor(x,dtype=torch.float32); target=torch.tensor(y,dtype=torch.float32)
    optimizer=torch.optim.Adam(model.parameters(),lr=.002)
    loss_fn=nn.BCEWithLogitsLoss()
    gen=torch.Generator().manual_seed(seed)
    model.train()
    for _ in range(epochs):
        for ids in torch.randperm(len(data),generator=gen).split(32):
            optimizer.zero_grad()
            loss=loss_fn(model(data[ids]),target[ids])
            loss.backward(); optimizer.step()
    model.eval()
    return model

def predict(model,x):
    import torch
    with torch.no_grad():
        return torch.sigmoid(model(torch.tensor([x],dtype=torch.float32)))[0].tolist()
