class ByteEncoding:
    def encode(self,text:str)->list[int]: return list(text.encode("utf-8"))
    def decode_single_token_bytes(self,token_id:int)->bytes: return bytes([token_id])
