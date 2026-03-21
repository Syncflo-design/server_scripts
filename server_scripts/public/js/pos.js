

$(document).ready(function () {

    let interval = setInterval(() => {
        
        if (cur_frm && cur_frm.doc && frappe && cur_pos) {
            cur_frm.doc.custom_sales_representative='asdasdasdsad';
            console.log("Custom POS logic loaded!!");
            
                let options = '';
                let salesrep = '';
                cur_frm.changeSalesRep = function(value){
                    cur_frm.doc.custom_sales_representative = value;
                }
                frappe.call({
                    method: "server_scripts.public.py.pos.get_sales_reps",
                    args:{
                        'pos_profile': cur_pos.pos_profile
                    },
                    callback: function(r) {
                        if (r.message) {
                            r.message.forEach(name => {
                                options+=`<option value='${name.user}'>${name.user}</option>`
                            });
                            salesrep = `<select type="text"  onchange="cur_frm.changeSalesRep(this.value)" autocomplete="off" class="input-with-feedback form-control ellipsis bold" maxlength="140" style="width:200px" id="salesrep">
                            <option>Select POS User</option>
                            ${options}
                            </select>`;
                            setTimeout(function(){
                                for(var i =0; i<$('div[class="page-title"]').length;i++){
                                    $('div[class="page-title"]')[i].innerHTML += salesrep;
                                    $('span[class="indicator-pill no-indicator-dot whitespace-nowrap blue"]')[i].style.marginRight="10px";
                                }
                            },500)
                           
                // document.getElementById("closePos").addEventListener("click", cur_pos.close_pos.bind(cur_pos));
                        }
                        
                    }
                });
                
            
            clearInterval(interval);

        }
    }, 1);
});



