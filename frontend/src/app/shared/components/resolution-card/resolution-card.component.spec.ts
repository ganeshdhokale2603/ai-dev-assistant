import { ComponentFixture, TestBed } from '@angular/core/testing';

import { ResolutionCardComponent } from './resolution-card.component';

describe('ResolutionCardComponent', () => {
  let component: ResolutionCardComponent;
  let fixture: ComponentFixture<ResolutionCardComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [ResolutionCardComponent]
    })
    .compileComponents();
    
    fixture = TestBed.createComponent(ResolutionCardComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
